# Unit-M24 — Infrastructure Design (AWS)

## AWS Resources

| Resource | Service | Purpose |
|---|---|---|
| API Server | ECS Fargate | FastAPI app, multi-AZ |
| Load Balancer | ALB | TLS termination, access logs habilitados (SECURITY-02) |
| Database | RDS PostgreSQL 16 | Encrypted at rest (KMS), TLS enforced |
| Cache/Sessions | ElastiCache Redis 7 | Rate limiting, refresh token blacklist |
| Secrets | AWS Secrets Manager | JWT private key, DB password, KMS key ARN |
| Audit archive | S3 + Object Lock | Audit logs > 90 días |
| KMS | AWS KMS | Encryption MFA secrets, audit logs at rest |
| Monitoring | CloudWatch + Grafana | Métricas, logs, alertas |
| Tracing | AWS X-Ray + OpenTelemetry | Distributed tracing |
| Alerting | SNS + PagerDuty | Critical alerts |

## Terraform Module Structure

```
infrastructure/modules/m24-core/
├── main.tf
├── variables.tf
├── outputs.tf
├── ecs.tf           # Fargate task definition, service
├── rds.tf           # PostgreSQL with RLS enabled
├── elasticache.tf   # Redis 7
├── secrets.tf       # Secrets Manager + KMS
├── s3.tf            # Audit archive bucket with object lock
├── iam.tf           # Least-privilege roles (SECURITY-06)
├── alb.tf           # ALB with access logs
├── waf.tf           # WAF rules (rate limiting, OWASP top 10)
└── monitoring.tf    # CloudWatch alarms, dashboards
```

## RDS Configuration (key settings)

```hcl
resource "aws_db_instance" "nomina_db" {
  engine               = "postgres"
  engine_version       = "16.4"
  instance_class       = "db.t4g.medium"  # dev; db.r6g.large for prod
  storage_encrypted    = true
  kms_key_id           = aws_kms_key.rds.arn
  iam_database_authentication_enabled = true
  performance_insights_enabled = true
  enabled_cloudwatch_logs_exports = ["postgresql"]
  backup_retention_period = 30
  backup_window           = "03:00-04:00"
  maintenance_window      = "sun:04:00-sun:05:00"
  multi_az               = true  # prod only
  deletion_protection    = true  # prod
  parameter_group_name   = aws_db_parameter_group.nomina.name
}

resource "aws_db_parameter_group" "nomina" {
  family = "postgres16"
  parameter {
    name  = "rds.force_ssl"
    value = "1"  # Force TLS on all connections (SECURITY-01)
  }
  parameter {
    name  = "log_statement"
    value = "ddl"
  }
}
```

## S3 Audit Archive

```hcl
resource "aws_s3_bucket" "audit_archive" {
  bucket = "nomina-audit-archive-${var.env}"
}

resource "aws_s3_bucket_object_lock_configuration" "audit" {
  bucket = aws_s3_bucket.audit_archive.id
  rule {
    default_retention {
      mode  = "COMPLIANCE"
      years = 5  # DIAN minimum
    }
  }
}

resource "aws_s3_bucket_public_access_block" "audit" {
  bucket = aws_s3_bucket.audit_archive.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "audit" {
  bucket = aws_s3_bucket.audit_archive.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.s3.arn
    }
  }
}
```

## CloudWatch Alarms

| Alarm | Threshold | Action |
|---|---|---|
| `m24_login_failure_rate_high` | > 10/min | Slack |
| `m24_rls_violation_attempts` | > 0 | PagerDuty CRITICAL |
| `m24_jwt_verify_p95_ms` | > 10ms | Slack |
| `m24_audit_log_write_failures` | > 0 | PagerDuty CRITICAL |
| `m24_db_connection_failures` | > 5/min | PagerDuty |
| `m24_secrets_rotation_failed` | any | PagerDuty |

## Network Security (SECURITY-07)

```
VPC
├── Public subnets (ALB only)
├── Private app subnets (ECS Fargate)
└── Private data subnets (RDS, ElastiCache)

Security groups:
- alb-sg: ingress 443/tcp from 0.0.0.0/0
- ecs-sg: ingress 8000/tcp from alb-sg only
- rds-sg: ingress 5432/tcp from ecs-sg only
- redis-sg: ingress 6379/tcp from ecs-sg only

NACLs: deny-by-default
```

## CI/CD Pipeline (GitHub Actions)

```yaml
stages:
  - lint (ruff, mypy --strict)
  - test (pytest with > 85% coverage)
  - security_scan (bandit, safety)
  - sbom (cyclonedx)
  - build (docker with pinned base image)
  - deploy_dev (terraform apply env/dev)
  - integration_tests (against dev)
  - deploy_prod (manual approval + 2 reviewers)
```
