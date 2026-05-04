# Unit-M01 — Infrastructure Design

Hereda el stack base de Unit-M24. Elementos específicos:

## AWS Resources adicionales
| Resource | Service | Purpose |
|---|---|---|
| KMS key (bank accounts) | AWS KMS | Cifrado de `cuenta_bancaria` |
| Redis namespace | ElastiCache (existing) | Caché de parámetros normativos |
| CloudWatch alarms | CloudWatch | Métricas de M01 (cargos < SMLMV, etc.) |

## KMS Key for Bank Accounts
```hcl
resource "aws_kms_key" "bank_accounts" {
  description             = "Encryption for employee bank account numbers"
  deletion_window_in_days = 30
  enable_key_rotation     = true
  policy = jsonencode({
    Statement = [
      {
        Sid    = "AllowAppRoleEncryptDecrypt"
        Effect = "Allow"
        Principal = { AWS = aws_iam_role.ecs_task.arn }
        Action = ["kms:Encrypt", "kms:Decrypt", "kms:DescribeKey"]
        Resource = "*"
      },
      {
        Sid    = "AllowAuditRead"
        Effect = "Allow"
        Principal = { AWS = aws_iam_role.audit_role.arn }
        Action = ["kms:DescribeKey"]
        Resource = "*"
      }
    ]
  })
}
```

## Seed of Catálogos
```
infrastructure/seeds/
├── bancos_colombia.csv      # ~25 entradas
├── eps_colombia.csv         # ~30 entradas
├── afp_colombia.csv         # 5 entradas
└── seed_catalogos.py        # Script idempotente Alembic data migration
```

## CloudWatch Alarms
| Alarm | Threshold | Action |
|---|---|---|
| `m01_cargos_below_smlmv` | > 0 | Slack #payroll-alerts (no PagerDuty) |
| `m01_persona_create_409_rate` | > 50/min | Slack — posible ataque o bug |
| `m01_bank_account_full_access` | > 5/hour | Slack — revisión |
| `m01_db_constraint_violations` | > 0 | PagerDuty — investigar |
