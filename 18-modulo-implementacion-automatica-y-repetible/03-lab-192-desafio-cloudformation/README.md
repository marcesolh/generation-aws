# Lab 192 · Desafío: AWS CloudFormation

> **AWS re/Start · Generation Chile** — Módulo 18 · Implementación automática y repetible

| | |
|---|---|
| **Servicios** | AWS CloudFormation, Amazon VPC, Amazon EC2 |
| **Herramientas** | AWS CLI, script Bash, `watch` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Escribir **mi propia plantilla** de CloudFormation y desplegarla **desde la AWS CLI**. La plantilla crea una VPC con su gateway de internet, una subred privada, un grupo de seguridad y una instancia EC2 t3.micro.

---

## 🛠️ Desarrollo

### 1. Elegir la AMI

En el catálogo de AMI tomé el ID de **Amazon Linux 2023** para us-west-2:

![Captura 1](img/c1.png)

### 2. Escribir la plantilla

📄 Plantilla completa: [`template.yaml`](template.yaml)

| Recurso lógico | Tipo | Detalle |
|---|---|---|
| `MyVPC` | `AWS::EC2::VPC` | 10.0.0.0/16, DNS habilitado, `Lab-VPC` |
| `InternetGateway` y `AttachGateway` | IGW y su asociación | `Lab-IGW` |
| `SecurityGroup` | `AWS::EC2::SecurityGroup` | SSH (22), `Lab-SG` |
| `PrivateSubnet` | `AWS::EC2::Subnet` | 10.0.1.0/24, `Lab-Private-Subnet` |
| `MyInstance` | `AWS::EC2::Instance` | t3.micro, Amazon Linux 2023, `Lab-EC2-Instance` |

En **Outputs** expongo `VpcId` e `InstanceId`.

![Captura 3](img/c3.png)

![Captura 4](img/c4.png)

### 3. Desplegar con un script

Dejé los comandos en un script, `desplegar.sh`, para poder repetir el despliegue:

```bash
#!/bin/bash
# Desplegar la pila usando las credenciales nativas del entorno del laboratorio
aws cloudformation create-stack --stack-name LabVpcEc2Stack \
  --template-body file://template.yaml --region us-west-2
```

![Captura 5](img/c5.png)

![Captura 6](img/c6.png)

### 4. Verificar el despliegue

```bash
aws cloudformation describe-stacks --stack-name LabVpcEc2Stack --region us-west-2
aws cloudformation describe-stack-resources --stack-name LabVpcEc2Stack --region us-west-2 --output table
watch -n 5 -d "aws cloudformation describe-stack-resources --stack-name LabVpcEc2Stack --region us-west-2 \
  --query 'StackResources[*].[ResourceType,ResourceStatus]' --output table"
```

La pila quedó en **`CREATE_COMPLETE`**, con todos sus recursos creados y las salidas `VpcId` e `InstanceId`:

![Captura 7](img/c7.png)

![Captura 8](img/c8.png)
![Captura 10](img/c10.png)
![Captura 10b](img/c10b.png)
![Captura 11](img/c11.png)

![Captura 12](img/c12.png)

![Captura 13](img/c13.png)

![Captura 14](img/c14.png)

![Captura 15](img/c15.png)

![Captura 16](img/c16.png)

---

## ✅ Resultado

Desplegué desde cero, con mi propia plantilla y por la CLI, una VPC con una instancia EC2. Comprobé el estado de cada recurso desde la terminal y en la consola.

> **Mejoras posibles:**
> - Hoy el grupo de seguridad permite SSH desde `0.0.0.0/0`. Lo ideal es parametrizar el CIDR de origen o usar Session Manager.
> - La AMI podría venir de un parámetro SSM, como en el lab 190, en vez de estar escrita a mano en la plantilla.

## 💡 Conceptos clave

- **Plantilla mínima de CloudFormation:** `AWSTemplateFormatVersion`, `Description`, `Resources` y `Outputs`.
- **`!Ref`:** une los recursos entre sí, por ejemplo la VPC con la subred, o la subred y el grupo de seguridad con la instancia.
- **Scripts de despliegue:** hacen que la creación de la infraestructura sea repetible y fácil de documentar.
- **`describe-stacks` y `describe-stack-resources`:** sirven para seguir el progreso y ver las salidas desde la terminal.

## 🔗 Recursos

- [Referencia de tipos de recursos de CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-template-resource-type-ref.html)
- [AWS CLI: cloudformation create-stack](https://docs.aws.amazon.com/cli/latest/reference/cloudformation/create-stack.html)

---

⬅️ [Lab 191 · Resolución de problemas en CloudFormation](../02-lab-191-solucion-de-problemas-en-cloudformation/) · [Índice](../../README.md)
