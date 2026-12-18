"""Architecture v2 runtime view: accounts, network tiers, EKS, AI zone, endpoints.

Build: python3 runtime.py  ->  ../runtime-v2.drawio, ../runtime-v2.svg, ../runtime-v2.png
"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import cairosvg
from model import Page, to_svg, to_drawio


def runtime():
    p = Page('RUNTIME', 'Runtime view: accounts, network tiers and services (production)', 1820, 1230,
             'Production design; demo uses the same modules at small sizes')
    p.n('USR', 'Users\nveterans, staff, partners', 'ext', 40, 110, 200, 64)
    p.n('CF', 'CloudFront + AWS WAF\nstatic sites from private S3', 'proc', 300, 110, 260, 64)
    p.n('CLAM', 'Internet, allow-listed only\nClamAV mirror, Cognito JWKS URL', 'ext', 640, 110, 260, 64)
    p.b('Management account', 1440, 80, 350, 120, 'box')
    p.n('ORG', 'AWS Organizations, SCPs\n(us-east-1 only), budgets, AI budget', 'ext', 1460, 115, 310, 64)
    p.b('TB3 Workload account (us-east-1)', 260, 220, 1150, 940)
    p.b('VPC: 2 Availability Zones in production, 1 in demo', 285, 255, 790, 885, 'box')
    p.b('Public subnets', 305, 290, 750, 120, 'box')
    p.n('ALB', 'Application Load Balancer\n+ AWS WAF', 'proc', 330, 325, 230, 64)
    p.n('NAT', 'NAT gateway, egress only\nClamAV updates, Cognito JWKS', 'proc', 620, 325, 300, 64)
    p.b('Private subnets: Amazon EKS (private API endpoint)', 305, 440, 750, 420, 'box')
    p.n('NGS', 'Node group shared\nrouter, auth, chat, scanner,\nemail sender, log collector', 'proc', 325, 500, 220, 100)
    p.n('VPE', 'VPC endpoints\nused by every node group\nwith its own pod roles:\nBedrock, S3, SQS, Secrets\nManager, KMS, ECR, STS,\nCloudWatch Logs, SES', 'proc', 325, 670, 220, 150)
    p.b('TB4-MD', 565, 475, 250, 645)
    p.n('NGM', 'Node group maryland\nMaryland API\nPod Identity: Maryland only', 'proc', 580, 500, 220, 100)
    p.b('TB4-VA', 820, 475, 250, 645)
    p.n('NGV', 'Node group virginia\nVirginia API\nPod Identity: Virginia only', 'proc', 835, 500, 220, 100)
    p.b('Isolated subnets: no route to the internet', 305, 880, 750, 240, 'box')
    p.n('RDI', 'RDS identity', 'store', 325, 1010, 220, 56)
    p.n('RDM', 'RDS org_maryland', 'store', 580, 1010, 220, 56)
    p.n('RDV', 'RDS org_virginia', 'store', 835, 1010, 220, 56)
    p.b('Regional services (reached only\nthrough VPC endpoints)', 1095, 255, 295, 885, 'box')
    p.n('S3', 'S3 uploads\none bucket per organization', 'store', 1110, 310, 265, 56)
    p.n('SQS', 'SQS queues\nper organization, with DLQ', 'store', 1110, 385, 265, 56)
    p.n('KMS', 'KMS keys\none per organization + shared', 'store', 1110, 460, 265, 56)
    p.n('SM', 'Secrets Manager\ndatabase passwords, signing key', 'ext', 1110, 535, 265, 56)
    p.n('ECR', 'ECR images\nsigned images only', 'store', 1110, 610, 265, 56)
    p.n('CWL', 'CloudWatch Logs, GuardDuty,\nSecurity Hub, CloudTrail', 'proc', 1110, 700, 265, 64)
    p.n('EBL', 'EventBridge +\nLambda responder', 'proc', 1110, 800, 265, 64)
    p.n('FH', 'Data Firehose\nsecurity log delivery', 'proc', 1110, 900, 265, 64)
    p.b('TB5 AI zone (in design)', 1440, 240, 350, 250)
    p.n('BR', 'Amazon Bedrock\nmodel + Guardrails, in-Region', 'ext', 1460, 285, 310, 64, zone='ai')
    p.n('KB', 'KB knowledge bases\none per organization, S3 Vectors', 'store', 1460, 390, 310, 64)
    p.n('COG', 'Amazon Cognito\nstaff pool, MFA required', 'ext', 1460, 560, 310, 64)
    p.n('SES', 'Amazon SES\nreached through a VPC endpoint', 'ext', 1460, 660, 310, 64)
    p.b('TB6 Log-archive account', 1440, 880, 350, 170)
    p.n('LA', 'S3 with Object Lock\nsecurity log, 12 months', 'store', 1460, 940, 310, 64)
    p.e('USR', 'CF', 'pages', '', 'HTTPS')
    p.e('USR', 'ALB', 'API requests', '', 'HTTPS', pts=[(140, 357)], lp=(160, 300))
    p.e('ALB', 'NGS', '', '', '')
    p.e('NAT', 'CLAM', 'signatures, public keys', '', 'HTTPS (egress)', lp=(870, 200))
    p.e('NGS', 'NGM', 'request + token', '', 'HTTPS (internal)', lp=(562, 640))
    p.e('NGS', 'NGV', 'request + token', '', 'HTTPS (internal)', pts=[(435, 620), (945, 620)], lp=(820, 640))
    p.e('NGS', 'VPE', '', '', '')
    p.e('NGS', 'RDI', 'identity user', '', 'Postgres over TLS', pts=[(300, 550), (300, 1038)], lp=(300, 950))
    p.e('NGM', 'RDM', 'Maryland user', '', 'Postgres over TLS', pts=[(780, 600), (780, 1010)], lp=(690, 950))
    p.e('NGV', 'RDV', 'Virginia user', '', 'Postgres over TLS', pts=[(1035, 600), (1035, 1010)], lp=(945, 950))
    p.e('VPE', 'CWL', 'private AWS API calls', '', 'HTTPS', pts=[(553, 745), (553, 470), (1088, 470), (1088, 732)], lp=(830, 470))
    p.e('VPE', 'BR', 'redacted text, retrieval', '', 'HTTPS (PrivateLink)', pts=[(553, 700), (553, 470), (1080, 470), (1080, 235), (1615, 235)], lp=(1250, 235))
    p.e('FH', 'LA', 'security events', '', 'cross-account', lp=(1410, 1000))
    p.note(40, 1185, 'Not run in production. The demo profile creates this with one Availability Zone, one small node per node group and small databases (section 6). Security settings are identical.')
    return p


if __name__ == '__main__':
    p = runtime(); v2 = os.path.dirname(here)
    svg = to_svg(p)
    open(os.path.join(v2, 'runtime-v2.svg'), 'w').write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(v2, 'runtime-v2.png'), output_width=p.w)
    open(os.path.join(v2, 'runtime-v2.drawio'), 'w').write(to_drawio([p]))
    print('ok')
