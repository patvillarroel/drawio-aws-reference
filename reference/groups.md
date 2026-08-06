# Group containers, AWS 2026 shape set

The 15 valid `grIcon` values, extracted from `Sidebar-AWS4.js` in the
jgraph/drawio repository. Any other name renders a container with no icon.

```
group_account
group_auto_scaling_group
group_aws_cloud
group_aws_cloud_alt
group_aws_step_functions_workflow
group_corporate_data_center
group_ec2_instance_contents
group_elastic_beanstalk
group_iot_greengrass
group_iot_greengrass_deployment
group_on_premise
group_region
group_security_group
group_spot_fleet
group_vpc2
```

**There is no `group_subnet`.** This is the single most common mistake.

## Exact styles

Shared base for every container:

```
points=[[0,0],[0.25,0],[0.5,0],[0.75,0],[1,0],[1,0.25],[1,0.5],[1,0.75],[1,1],[0.75,1],[0.5,1],[0.25,1],[0,1],[0,0.75],[0,0.5],[0,0.25]];outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=12;fontStyle=0;shape=mxgraph.aws4.group;verticalAlign=top;align=left;spacingLeft=30;dashed=0;
```

Then, by container type:

| Container | Style suffix |
|---|---|
| AWS Cloud | `grIcon=mxgraph.aws4.group_aws_cloud_alt;strokeColor=#232F3E;fillColor=none;fontColor=#232F3E;` |
| Region | `grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;fillColor=none;fontColor=#147EBA;dashed=1;` |
| VPC | `grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF;fillColor=none;fontColor=#AAB7B8;` |
| Private subnet | `grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#00A4A6;fillColor=#E6F6F7;fontColor=#147EBA;` |
| Public subnet | `grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#7AA116;fillColor=#F2F6E8;fontColor=#248814;` |
| Security group | `grIcon=mxgraph.aws4.group_security_group;strokeColor=#DD3522;fillColor=none;fontColor=#DD3522;` |
| Corporate data center | `grIcon=mxgraph.aws4.group_corporate_data_center;strokeColor=#7D8998;fillColor=none;fontColor=#7D8998;` |
| On-premise server | `grIcon=mxgraph.aws4.group_on_premise;strokeColor=#7D8998;fillColor=none;fontColor=#5A6C86;` |
| Auto Scaling group | `grIcon=mxgraph.aws4.group_auto_scaling_group;strokeColor=#ED7100;fillColor=none;fontColor=#ED7100;dashed=1;` |
| AWS account | `grIcon=mxgraph.aws4.group_account;strokeColor=#E7157B;fillColor=none;fontColor=#E7157B;` |

## Usual nesting

AWS Cloud contains Region. Region contains VPC. VPC contains subnets. Subnets
contain the compute resources.

Regional services that do not live inside a VPC (S3, CloudFront, IAM, KMS,
CloudTrail, Lambda without VPC attachment) sit inside the AWS Cloud container
but outside the VPC.

When networking is not the subject of the diagram, drop the Region and subnet
levels and keep only AWS Cloud and VPC. Fewer boxes read better.

## Shapes outside the resource catalog

These are not `resourceIcon` nodes. They are used directly as `shape`:

| Element | Style |
|---|---|
| Users | `shape=mxgraph.aws4.users;fillColor=#232F3D;strokeColor=none;` |
| Single user | `shape=mxgraph.aws4.user;fillColor=#232F3D;strokeColor=none;` |
| Traditional server | `shape=mxgraph.aws4.traditional_server;fillColor=#7D8998;strokeColor=none;` |
| Internet | `shape=mxgraph.aws4.internet_alt1;fillColor=#7D8998;strokeColor=none;` |
| Generic client | `shape=mxgraph.aws4.client;fillColor=#7D8998;strokeColor=none;` |

All of them also carry
`sketch=0;outlineConnect=0;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;aspect=fixed;pointerEvents=1;`
