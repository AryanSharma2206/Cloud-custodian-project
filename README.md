# Automated AWS Cost Optimization Project (Cloud Custodian) 🧹

This project is a serverless, event-driven solution built on AWS to automatically detect and report on cloud infrastructure waste, helping to reduce cloud costs. It demonstrates key DevOps principles like Infrastructure as Code (IaC), serverless computing, and automated governance.

The system is designed to run on a daily schedule, scan the AWS account for common sources of waste, and send a concise report to an administrator via email.

---
## 🚀 Features

-   **Idle EC2 Instance Detection:** Identifies EC2 instances with CPU utilization below a defined threshold over a set period.
-   **Unattached EBS Volume Detection:** Finds costly EBS volumes that are not attached to any running instance.
-   **Automated Reporting:** Runs on a daily schedule and sends a summary report via email using Amazon SNS.
-   **Infrastructure as Code:** The entire infrastructure is defined and managed using Terraform for full automation and reproducibility.

---
## 🛠️ Tech Stack

-   **Cloud:** AWS
-   **Core AWS Services:** Lambda, EventBridge, SNS, IAM, CloudWatch
-   **Infrastructure as Code:** Terraform
-   **Scripting:** Python 3 with Boto3 SDK

---
## ⚙️ Deployment & Testing Workflow

The entire project can be deployed and managed from a Linux CLI.

### **1. Deployment**

After configuring the `main.tf` file with your email, the infrastructure is deployed using `terraform apply`.

### **2. Email Subscription**

You must confirm your subscription to the SNS topic to receive reports. You will receive an email like this:

![Subscription Confirmation](cloud-custodian-project-images/Subscription%20Confirmation.png)

After clicking the link, your subscription is confirmed.

![Subscription Confirmed](cloud--custodian-project-images/Subscription%20confirmed!.png)

### **3. Manual Testing**
The Lambda function can be tested manually from the CLI to verify its operation without waiting for the daily schedule.

![AWS Lambda Invoke Command](cloud-custodian-project-images/aws%20lambda%20invoke.png)

### **4. Daily Report**
Once the function runs (either manually or on schedule), a report is generated and sent to the confirmed email address.

![Daily Report Email](cloud-custodian-project-images/Daily%20AWS%20Cost%20Optimization%20Report.png)

### **5. Unsubscribe Notifications**
The system also correctly handles deactivations, such as when an email provider bounces a message.

![Unsubscribe Email](cloud-custodian-project-images/Unsubscribe%20Confirmation.png)

### **6. Cleanup**
When the project is no longer needed, all AWS resources can be cleanly destroyed with a single command, ensuring no leftover costs.

![Terraform Destroy Command](cloud-custodian-project-images/Terraform-destroy.png)

---
## 📋 How to Set Up

1.  **Prerequisites:**
    -   AWS Account
    -   Terraform installed
    -   AWS CLI configured with appropriate credentials

2.  **Configuration:**
    -   Clone the repository: `git clone https://github.com/AryanSharma2206/Cloud-custodian-project.git`
    -   Navigate to the project directory: `cd Cloud-custodian-project`
    -   Update the `main.tf` file with your email address for SNS notifications.

3.  **Deployment:**
    -   Initialize Terraform: `terraform init`
    -   Review the plan: `terraform plan`
    -   Apply the configuration: `terraform apply`

4.  **Confirmation:**
    -   After applying, you **must confirm the SNS subscription** by clicking the link sent to your email.



---

**Aryan Sharma**  
B.Tech CSE (AI & DS) | Poornima University  
GitHub: [@AryanSharma2206](https://github.com/AryanSharma2206)  
LinkedIn: [linkedin.com/in/aryan-sharma2206](https://www.linkedin.com/in/aryan-sharma-a2a240353/)  
Location: Jaipur, India
---

