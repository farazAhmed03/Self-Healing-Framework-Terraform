from __future__ import annotations

import argparse
import os
import sys

import boto3


def require_explicit_authorization(confirm: bool) -> None:
    enabled = os.getenv("ENABLE_REAL_AWS_DRIFT", "false").lower() == "true"
    if not (enabled and confirm):
        raise SystemExit(
            "Real AWS drift injection is disabled. Use an isolated sandbox, set "
            "ENABLE_REAL_AWS_DRIFT=true, and pass --confirm."
        )


def public_ssh(group_id: str, region: str) -> None:
    ec2 = boto3.client("ec2", region_name=region)
    ec2.authorize_security_group_ingress(
        GroupId=group_id,
        IpPermissions=[
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "IpRanges": [
                    {
                        "CidrIp": "0.0.0.0/0",
                        "Description": "FYP controlled drift experiment",
                    }
                ],
            }
        ],
    )


def stop_cloudtrail(name: str, region: str) -> None:
    cloudtrail = boto3.client("cloudtrail", region_name=region)
    cloudtrail.stop_logging(Name=name)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inject one controlled drift into an isolated AWS sandbox."
    )
    parser.add_argument(
        "scenario", choices=["public-ssh", "stop-cloudtrail"]
    )
    parser.add_argument("--resource-id", required=True)
    parser.add_argument("--region", default=os.getenv("AWS_REGION", "us-east-1"))
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()

    require_explicit_authorization(args.confirm)
    print(
        "WARNING: This command intentionally makes a sandbox resource less secure. "
        "Do not use a production account."
    )

    if args.scenario == "public-ssh":
        public_ssh(args.resource_id, args.region)
    else:
        stop_cloudtrail(args.resource_id, args.region)

    print("Controlled drift injected. Run the detector and remediate immediately.")


if __name__ == "__main__":
    main()
