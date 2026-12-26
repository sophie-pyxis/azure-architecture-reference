"""Speak the real S3 and SQS protocols, against an emulator on this computer.

What it does: fits both ports to boto3, the official AWS library for Python.
Who calls it: the demo and tests/test_adapters.py, which start the moto emulator first.
What it returns: S3Store and SqsQueue; isolation.py makes a real account unreachable.

    lab -> S3Store / SqsQueue -> boto3 -> HTTP -> moto on 127.0.0.1
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# The redrive policy of SQS is a JSON text inside an attribute.
import json

# boto3 builds its clients at run time, so their methods have no static types.
from typing import Any

# Only the AWS adapter needs this library; the labs do not.
from boto3.session import Session

# boto3 reports every refused request with this one class.
from botocore.exceptions import ClientError

# Real credentials must be out of sight before a session exists.
from archlab.isolation import isolate, local

# The shape of a delivery is the same for all queues.
from archlab.ports import Message


# One place builds clients, so the safety rule cannot be forgotten.
def client(service: str, endpoint: str) -> Any:
    """Return a client for an emulator; refuse any address outside this computer."""
    # Hide the profiles that the reader may have on disk.
    isolate()
    # A new session reads the clean environment; the shared default session may be older.
    session = Session(aws_access_key_id="testing", aws_secret_access_key="testing", region_name="us-east-1")
    # local() stops here when the address points anywhere else.
    return session.client(service, endpoint_url=local(endpoint))


# S3 has no folders: the slash in a key is only a character.
class S3Store:
    """The object store port on S3."""

    # The bucket is created here, because an emulator starts empty.
    def __init__(self, endpoint: str, bucket: str) -> None:
        """Connect and create the bucket."""
        # All calls go through one client, which reuses its connection.
        self.s3 = client("s3", endpoint)
        # Bucket names are shared by all accounts on the real S3; here any name is free.
        self.bucket = bucket
        # In us-east-1 no location is given; other regions require one.
        self.s3.create_bucket(Bucket=bucket)

    # Same promise as the port: silent replacement.
    def put(self, key: str, data: bytes) -> None:
        """Write an object and replace the old one."""
        # S3 is strongly consistent, so the next read sees this write.
        self.s3.put_object(Bucket=self.bucket, Key=key, Body=data)

    # The header If-None-Match: * asks S3 itself to do the check.
    def put_if_absent(self, key: str, data: bytes) -> bool:
        """Write only when the key is free."""
        # The refusal arrives as an exception.
        try:
            # The star means "any existing object", whatever its content.
            self.s3.put_object(Bucket=self.bucket, Key=key, Body=data, IfNoneMatch="*")
        # Only two refusals mean "somebody was first".
        except ClientError as error:
            # 412: the key exists. 409: another write to the key ended at the same moment.
            if error.response["ResponseMetadata"]["HTTPStatusCode"] in (409, 412):
                # The caller reads again and tries the next version.
                return False
            # Anything else is a real failure and must be seen.
            raise
        # The object is ours.
        return True

    # The port promises KeyError, so the AWS error is translated.
    def get(self, key: str) -> bytes:
        """Read an object, or raise KeyError."""
        # A missing key arrives as an exception too.
        try:
            # The body is a stream; read() brings it into memory.
            return bytes(self.s3.get_object(Bucket=self.bucket, Key=key)["Body"].read())
        # boto3 creates this class on the client itself.
        except self.s3.exceptions.NoSuchKey as error:
            # The original error stays attached for the person who debugs.
            raise KeyError(key) from error

    # One page holds at most 1,000 names, so a single call would hide the rest.
    def keys(self, prefix: str) -> list[str]:
        """List the names under a prefix, sorted."""
        # The paginator asks again until the last page.
        pages = self.s3.get_paginator("list_objects_v2").paginate(Bucket=self.bucket, Prefix=prefix)
        # An empty page has no Contents field at all.
        return [item["Key"] for page in pages for item in page.get("Contents", [])]

    # S3 answers the same for a key that never existed.
    def delete(self, key: str) -> None:
        """Remove an object; a missing one is not an error."""
        # With versioning on, S3 would only hide the object; here it is off.
        self.s3.delete_object(Bucket=self.bucket, Key=key)


# Unlike Service Bus, SQS needs a second queue, created and linked by us.
class SqsQueue:
    """The queue port on SQS, in a standard queue."""

    # Without a redrive policy a message on SQS fails again and again until it expires.
    def __init__(self, endpoint: str, name: str, max_deliveries: int = 10) -> None:
        """Connect, then create the dead-letter queue and the main queue."""
        # All calls go through one client, which reuses its connection.
        self.sqs = client("sqs", endpoint)
        # The dead-letter queue must exist before the main queue can point to it.
        self.dead_url = self.sqs.create_queue(QueueName=f"{name}-dead")["QueueUrl"]
        # The policy uses the resource name (ARN), not the address.
        details = self.sqs.get_queue_attributes(QueueUrl=self.dead_url, AttributeNames=["QueueArn"])
        # The rule: after this many deliveries, move the message there.
        policy = {"deadLetterTargetArn": details["Attributes"]["QueueArn"], "maxReceiveCount": max_deliveries}
        # Thirty seconds is the default loan; it must be longer than the work.
        attributes = {"RedrivePolicy": json.dumps(policy), "VisibilityTimeout": "30"}
        # Calls use the address of the queue, not its name.
        self.url = self.sqs.create_queue(QueueName=name, Attributes=attributes)["QueueUrl"]

    # A lost answer makes boto3 send again, so duplicates can start here already.
    def send(self, body: str) -> None:
        """Store a message."""
        # A standard queue accepts the same body many times.
        self.sqs.send_message(QueueUrl=self.url, MessageBody=body)

    # The count is not sent unless we ask for it.
    def receive(self) -> Message | None:
        """Lend one message."""
        # Without this name the poison would look like a first delivery.
        wanted = ["ApproximateReceiveCount"]
        # One at a time keeps the loan short; production code asks for up to ten.
        answer = self.sqs.receive_message(QueueUrl=self.url, MessageSystemAttributeNames=wanted)
        # An empty queue answers with no Messages field.
        for item in answer.get("Messages", []):
            # The receipt handle changes with each delivery.
            return Message(item["Body"], item["ReceiptHandle"], int(item["Attributes"][wanted[0]]))
        # Nothing is ready now.
        return None

    # On SQS to complete is to delete.
    def complete(self, message: Message) -> None:
        """Forget the message for good."""
        # The receipt proves that this consumer holds the loan.
        self.sqs.delete_message(QueueUrl=self.url, ReceiptHandle=message.receipt)

    # SQS has no "abandon"; ending the loan now has the same effect.
    def abandon(self, message: Message) -> None:
        """Give the message back at once."""
        # Zero seconds of invisibility make it ready for the next receive.
        self.sqs.change_message_visibility(QueueUrl=self.url, ReceiptHandle=message.receipt, VisibilityTimeout=0)

    # SQS moves a message on the next receive, so the main queue must be read once more first.
    def dead_letters(self) -> list[str]:
        """Return the messages that failed too many times, and lend them to us."""
        # The bodies are enough to find the orders.
        found: list[str] = []
        # Each answer brings ten messages at most.
        while batch := self.sqs.receive_message(QueueUrl=self.dead_url, MaxNumberOfMessages=10).get("Messages"):
            # They stay in the queue, only invisible for a while.
            found.extend(item["Body"] for item in batch)
        # An empty list is the good result.
        return found
