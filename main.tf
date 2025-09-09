# main.tf

# Configure the AWS Provider
provider "aws" {
  region = "ap-south-1" # ✅ Mumbai region
}

# --- 1. SNS Topic for Notifications ---
resource "aws_sns_topic" "notifications" {
  name = "CloudCustodianNotifications"
}

resource "aws_sns_topic_subscription" "email_subscription" {
  topic_arn = aws_sns_topic.notifications.arn
  protocol  = "email"
  endpoint  = "2023btechaidsaryan13820@poornima.edu.in" # ✅ Your email
}

# --- 2. IAM Role for the Lambda Function ---
data "aws_iam_policy_document" "lambda_policy" {
  statement {
    actions = [
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents"
    ]
    resources = ["arn:aws:logs:*:*:*"]
  }
  statement {
    actions = [
      "ec2:DescribeInstances",
      "ec2:DescribeVolumes",
      "cloudwatch:GetMetricStatistics",
      "sns:Publish"
    ]
    resources = ["*"]
  }
}

resource "aws_iam_role" "lambda_exec_role" {
  name               = "cloud-custodian-lambda-role"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17",
    Statement = [{
      Action    = "sts:AssumeRole",
      Effect    = "Allow",
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "lambda_role_policy" {
  name   = "cloud-custodian-permissions"
  role   = aws_iam_role.lambda_exec_role.id
  policy = data.aws_iam_policy_document.lambda_policy.json
}

# --- 3. The Lambda Function ---
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_file = "lambda_function.py"
  output_path = "lambda_function.zip"
}

resource "aws_lambda_function" "cost_optimizer_lambda" {
  filename         = data.archive_file.lambda_zip.output_path
  function_name    = "CloudCustodian"
  role             = aws_iam_role.lambda_exec_role.arn
  handler          = "lambda_function.lambda_handler"
  runtime          = "python3.9"
  timeout          = 60
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  environment {
    variables = {
      REGION        = "ap-south-1" # ✅ Mumbai region
      SNS_TOPIC_ARN = aws_sns_topic.notifications.arn
    }
  }
}

# --- 4. The EventBridge Scheduler ---
resource "aws_cloudwatch_event_rule" "daily_trigger" {
  name                = "daily-cloud-custodian-trigger"
  schedule_expression = "cron(0 22 * * ? *)"
}

resource "aws_cloudwatch_event_target" "lambda_target" {
  rule      = aws_cloudwatch_event_rule.daily_trigger.name
  target_id = "TriggerLambda"
  arn       = aws_lambda_function.cost_optimizer_lambda.arn
}

resource "aws_lambda_permission" "allow_cloudwatch" {
  statement_id  = "AllowExecutionFromCloudWatch"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.cost_optimizer_lambda.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.daily_trigger.arn
}
