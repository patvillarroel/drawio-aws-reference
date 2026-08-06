# Examples

## `serverless-api.drawio`

A six-node serverless architecture built to the spec in `SKILL.md`: Route 53,
CloudFront, S3, API Gateway, Lambda, DynamoDB. It passes the validator with no
findings and is a reasonable starting point for structure, spacing and edge
anchors.

```bash
python3 ../scripts/validate.py serverless-api.drawio
```

## `comparison-without-skill.drawio` and `comparison-with-skill.drawio`

The same architecture, twice. The first is what a model typically produces
without any guidance: generic rounded rectangles, one fill color, no containers,
no visual hierarchy. The second uses the AWS 2026 shape set with proper anchors,
family colors and a cloud container.

Both are the honest output of the same request. The first is not sabotaged.

## Regenerating the README screenshots

The main README shows three before-and-after pairs. The mapping is:

| Pair | Without the skill | With the skill |
|---|---|---|
| example1 | `comparison-without-skill.drawio` | `comparison-with-skill.drawio` |
| example2 | `comparison-vpc-without-skill.drawio` | `vpc-dataconnect-en.drawio` |
| example3 | `comparison-ticket-without-skill.drawio` | `ticket-platform.drawio` |

To export:

1. Set the theme to Light first (Extras > Theme). draw.io inverts colors when
   exporting in dark mode: white label backgrounds turn black, and edges using
   the default black stroke turn white and disappear against the background.
2. File > Export as > PNG, 200% zoom, 10px border, transparent background off.
3. Save into `images/` as `exampleN-no-skill.drawio.png` and
   `exampleN-with-skill.drawio.png`.

## `ticket-platform.drawio`

The dense case: an internal ticketing platform in us-east-2 with 19 nodes and 20
flows. CloudFront and S3 for static delivery, an ALB spanning two AZs, a single
EC2 and a single RDS instance, an SQS to Lambda to DynamoDB to SNS async chain
with a dead-letter queue, and CloudWatch monitoring three resources.

Worth reading for how vertical channels were chosen before any edge was written.
The four free channels in that diagram are 290-330, 458-630, 1200-1280 and
1618-1755, and every waypoint turn lands inside one of them.

## `vpc-dataconnect-en.drawio`

The English twin of `vpc-dataconnect.drawio`. Same geometry, same routing, labels
translated. AWS resource names are unchanged, which is the rule: descriptive text
follows the user's language, service and resource names stay in their original
form.

## `comparison-*-without-skill.drawio`

Generic-shape versions of the VPC and ticket platform diagrams, for the
before-and-after in the main README. They are honest output, not sabotaged: plain
rounded rectangles, one fill color, plain containers, default routing.
