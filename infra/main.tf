provider "aws" {
  region = "us-east-1"
}

# Open security group: SSH and the app port reachable from anywhere on the
# internet, plus an unrestricted egress rule.
resource "aws_security_group" "app_sg" {
  name        = "notes-app-sg"
  description = "Security group for vulnerable-notes app tier"

  ingress {
    description = "SSH from anywhere"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "App port from anywhere"
    from_port   = 5000
    to_port     = 5000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# Public, unencrypted S3 bucket with versioning off and no access logging.
resource "aws_s3_bucket" "attachments" {
  bucket = "vulnerable-notes-attachments"
}

resource "aws_s3_bucket_public_access_block" "attachments" {
  bucket                  = aws_s3_bucket.attachments.id
  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

resource "aws_s3_bucket_acl" "attachments" {
  bucket = aws_s3_bucket.attachments.id
  acl    = "public-read"
}

# RDS instance with no encryption at rest, a publicly accessible endpoint,
# and the password inlined in plain text instead of via a secrets manager.
resource "aws_db_instance" "notes_db" {
  identifier             = "notes-prod-db"
  engine                 = "postgres"
  instance_class         = "db.t3.micro"
  allocated_storage      = 20
  username               = "notes_admin"
  password               = "Sup3rSecretPass!"
  storage_encrypted      = false
  publicly_accessible    = true
  skip_final_snapshot    = true
  vpc_security_group_ids = [aws_security_group.app_sg.id]
}

# IAM policy attached to the app role grants far more than the app needs —
# full S3 and full EC2 instead of scoped, resource-specific actions.
resource "aws_iam_role_policy" "app_role_policy" {
  name = "notes-app-policy"
  role = aws_iam_role.app_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:*", "ec2:*"]
        Resource = "*"
      }
    ]
  })
}

resource "aws_iam_role" "app_role" {
  name = "notes-app-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })
}
