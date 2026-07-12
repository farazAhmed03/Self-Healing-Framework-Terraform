# API examples

## Health

```bash
curl http://127.0.0.1:8000/health
```

## Process a drift event

```bash
curl -X POST http://127.0.0.1:8000/events/process \
  -H "Content-Type: application/json" \
  -d '{
    "approved": false,
    "event": {
      "drift_type": "security_group_public_ssh",
      "resource_id": "sg-demo",
      "resource_type": "aws_security_group",
      "before": {"cidr": "10.0.0.0/24", "port": 22},
      "after": {"cidr": "0.0.0.0/0", "port": 22, "public_exposure": true},
      "source": "cloudtrail",
      "actor": "arn:aws:iam::111122223333:user/student",
      "terraform_actions": ["update"],
      "metadata": {"affected_resources": 1}
    }
  }'
```

## Audit records

```bash
curl http://127.0.0.1:8000/audit
```

## Metrics

```bash
curl http://127.0.0.1:8000/metrics
```
