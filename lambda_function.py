# lambda_function.py
import boto3
import os
from datetime import datetime, timedelta

# --- Configuration loaded from Lambda Environment Variables ---
CPU_THRESHOLD = float(os.environ.get('CPU_THRESHOLD', '5.0'))
IDLE_PERIOD_DAYS = int(os.environ.get('IDLE_PERIOD_DAYS', '7'))
REGION = 'ap-south-1'  # Hardcoded to Mumbai region
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN')

# Initialize AWS clients
ec2 = boto3.client('ec2', region_name=REGION)
cloudwatch = boto3.client('cloudwatch', region_name=REGION)
sns = boto3.client('sns', region_name=REGION)

def find_unattached_volumes():
    """Finds all EBS volumes in the 'available' state."""
    volumes = ec2.describe_volumes(Filters=[{'Name': 'status', 'Values': ['available']}])
    return [vol['VolumeId'] for vol in volumes['Volumes']]

def find_idle_instances():
    """Finds EC2 instances with average CPU below a threshold for a specified period."""
    idle_instances = []
    instances = ec2.describe_instances(Filters=[{'Name': 'instance-state-name', 'Values': ['running']}])
    
    for reservation in instances['Reservations']:
        for instance in reservation['Instances']:
            instance_id = instance['InstanceId']
            
            # Query CloudWatch for the average CPU utilization
            metrics = cloudwatch.get_metric_statistics(
                Namespace='AWS/EC2',
                MetricName='CPUUtilization',
                Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
                StartTime=datetime.utcnow() - timedelta(days=IDLE_PERIOD_DAYS),
                EndTime=datetime.utcnow(),
                Period=86400 * IDLE_PERIOD_DAYS,  # Check the average over the entire period
                Statistics=['Average']
            )
            
            if metrics['Datapoints'] and metrics['Datapoints'][0]['Average'] < CPU_THRESHOLD:
                idle_instances.append(f"{instance_id} (Avg CPU: {metrics['Datapoints'][0]['Average']:.2f}%)")
                
    return idle_instances

def lambda_handler(event, context):
    """
    Main Lambda handler function. Finds wasteful resources and sends a report.
    """
    print("Starting Cloud Custodian scan...")
    
    unattached_vols = find_unattached_volumes()
    idle_insts = find_idle_instances()
    
    # --- Build the Report ---
    report = f"AWS Cost Optimization Report - {datetime.utcnow().strftime('%Y-%m-%d')}\n"
    report += "=================================================\n\n"
    
    if unattached_vols:
        report += f"🔎 Found {len(unattached_vols)} Unattached EBS Volumes:\n"
        for vol_id in unattached_vols:
            report += f"  - {vol_id}\n"
    else:
        report += "✅ No Unattached EBS Volumes found.\n"
        
    report += "\n"
    
    if idle_insts:
        report += f"😴 Found {len(idle_insts)} Idle EC2 Instances (CPU < {CPU_THRESHOLD}%):\n"
        for inst_details in idle_insts:
            report += f"  - {inst_details}\n"
    else:
        report += "✅ No Idle EC2 Instances found.\n"
        
    print("--- REPORT ---")
    print(report)
    print("--------------")

    # --- Send the Report via SNS ---
    if SNS_TOPIC_ARN:
        try:
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject="Daily AWS Cost Optimization Report",
                Message=report
            )
            print(f"Report successfully sent to SNS topic: {SNS_TOPIC_ARN}")
        except Exception as e:
            print(f"Error sending report to SNS: {e}")
            
    return {'statusCode': 200, 'body': report}
