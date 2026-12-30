"""NovaPay architecture, drawn as code (English version, identifiers removed).

Requires Graphviz and `pip install diagrams`. Run: python3 diagram.py
"""
from diagrams import Cluster, Diagram, Edge
from diagrams.aws.compute import EC2, Lambda
from diagrams.aws.database import Dynamodb
from diagrams.aws.integration import Eventbridge
from diagrams.aws.management import Cloudwatch
from diagrams.aws.network import APIGateway, CloudFront
from diagrams.aws.storage import EBS, S3
from diagrams.onprem.client import User

RED = "#c8102e"
FONT = "DejaVu Sans"
RISK = {"bgcolor": "#fdeaea", "pencolor": RED, "penwidth": "3", "fontname": FONT,
        "fontsize": "16", "margin": "22"}
SAFE = {"bgcolor": "#e8f4fc", "pencolor": "#9bbdd3", "fontname": FONT,
        "fontsize": "16", "margin": "22"}


def flow(label):
    return Edge(label=label, color="#555555", fontname=FONT, fontsize="13")


def risk(label, **kw):
    return Edge(label=label, color=RED, fontcolor=RED, fontname=FONT,
                fontsize="13", penwidth="2.5", **kw)


with Diagram(
    "NovaPay: how a payment flows and how merchants get paid (risks in red)",
    filename="novapay", outformat="png", show=False, direction="LR",
    graph_attr={"fontname": FONT, "fontsize": "24", "labelloc": "t", "pad": "0.5",
                "nodesep": "0.75", "ranksep": "1.7", "dpi": "110"},
    node_attr={"fontname": FONT, "fontsize": "13", "height": "2.1"},
):
    customer = User("Customer phone\n(buys a coffee)")

    with Cluster("Front door", graph_attr=SAFE):
        site = CloudFront("CloudFront\nno web firewall")
        pages = S3("Website files\nprivate bucket")

    with Cluster("Checkout (serverless)", graph_attr=SAFE):
        api = APIGateway("HTTP API\nno login required")
        app = Lambda("Payments app")

    with Cluster("SINGLE POINT OF FAILURE\nLegacy server, built by hand, open to the internet",
                 graph_attr=RISK):
        server = EC2("Payout server\n1 instance, 1 zone\nonly one that\npays merchants")
        disk = EBS("8 GB disk\n0 snapshots")

    with Cluster("NO BACKUPS\nMoney data: no point-in-time recovery", graph_attr=RISK):
        payments = Dynamodb("payments")
        ledger = Dynamodb("ledger")
        refunds = Dynamodb("refunds")
        payouts = Dynamodb("payouts\nsame payout recorded twice\non 8 nights")

    with Cluster("Other storage", graph_attr=SAFE):
        receipts = S3("Receipts\npublic bucket")
        backups = S3("Backups\n0 objects")

    with Cluster("Schedules and alarms", graph_attr=SAFE):
        clock = Eventbridge("Scheduler\n5:55 pm Chicago")
        idle = Cloudwatch("Idle alarm\n30 minutes")

    customer >> flow("1. opens /pay") >> site
    site >> flow("2. page files") >> pages
    site >> flow("3. pays") >> api
    api >> flow("4. runs") >> app
    app >> flow("5. saves payment") >> payments
    app >> flow("6. writes ledger") >> ledger
    app >> flow("") >> refunds
    app >> flow("stores receipt") >> receipts
    clock >> flow("7. starts server") >> server
    idle >> flow("stops server") >> server
    server - Edge(color="#555555") - disk
    server >> risk("8. 6:00 pm payout,\nsent twice") >> api
    app >> risk("9. records payout") >> payouts
    server >> risk("no copy arrives", style="dashed") >> backups
