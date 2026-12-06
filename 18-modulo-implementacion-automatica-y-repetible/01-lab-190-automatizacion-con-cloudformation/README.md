# Lab 190 · Automatización de implementaciones con AWS CloudFormation

> **AWS re/Start · Generation Chile** — Módulo 18 · Implementación automática y repetible

| | |
|---|---|
| **Servicios** | AWS CloudFormation, Amazon VPC, Amazon S3, Amazon EC2, AWS Systems Manager (Parameter Store público) |
| **Herramientas** | Consola de CloudFormation, plantillas YAML (VS Code) |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Construir infraestructura como código (**IaC**) por etapas, siempre sobre la misma pila:

1. **Crear** una pila con una VPC y una subred pública.
2. **Actualizarla** para agregar un bucket de S3.
3. **Actualizarla** otra vez para agregar una instancia EC2.
4. **Eliminarla**, junto con todos sus recursos.

## 🏗️ Arquitectura

![VPC con subred pública y gateway de internet](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Implementar la pila

La plantilla `task1.yaml` define:
- **parámetros** para los CIDR (`LabVpcCidr` = 10.0.0.0/20 y `PublicSubnetCidr` = 10.0.0.0/24);
- **recursos**: VPC, gateway de internet, subred pública, tabla de rutas con 0.0.0.0/0 → IGW y grupo de seguridad.

![Captura 1](img/c1.png)

En CloudFormation creé la pila **`Lab`** subiendo la plantilla, revisé los parámetros y la lancé:

![Captura 2](img/c2.png)

![Captura 3](img/c3.png)

![Captura 4](img/c4.png)

![Captura 5](img/c5.png)

![Captura 6](img/c6.png)

![Captura 7](img/c7.png)

![Captura 8](img/c8.png)

![Captura 9](img/c9.png)

![Captura 10](img/c10.png)

![Captura 11](img/c11.png)

![Captura 12](img/c12.png)

La pila pasó de `CREATE_IN_PROGRESS` a **`CREATE_COMPLETE`**, y la VPC apareció en la consola:

![Captura 13](img/c13.png)

![Captura 14](img/c14.png)

![Captura 15](img/c15.png)

![Captura 16](img/c16.png)

### Tarea 2: Agregar un bucket de S3 a la pila

Agregué a la plantilla un recurso `S3Bucket` (`AWS::S3::Bucket`) y **actualicé la pila** reemplazando la plantilla. Antes de aplicar, el **conjunto de cambios** mostró exactamente qué iba a pasar: **Add S3Bucket**.

![Conjunto de cambios: Add bucket](img/changeset-bucket.png)

![Captura 17](img/c17.png)

![Captura 18](img/c18.png)

![Captura 19](img/c19.png)

![Captura 20](img/c20.png)

![Captura 21](img/c21.png)

![Captura 22](img/c22.png)

![Captura 23](img/c23.png)

![Captura 24](img/c24.png)

![Captura 25](img/c25.png)

![Captura 26](img/c26.png)

![Captura 27](img/c27.png)

![Captura 28](img/c28.png)

### Tarea 3: Agregar una instancia EC2

Agregué el parámetro **`AmazonLinuxAMIID`**, que lee el AMI más reciente desde el **Parameter Store público** (`/aws/service/ami-amazon-linux-latest/amzn2-ami-hvm-x86_64-gp2`), y el recurso **`AppServer`** (t3.micro, en la subred pública y con el grupo de seguridad de la pila):

```yaml
AppServer:
  Type: AWS::EC2::Instance
  Properties:
    ImageId: !Ref AmazonLinuxAMIID
    InstanceType: t3.micro
    SecurityGroupIds:
      - !Ref AppSecurityGroup
    SubnetId: !Ref PublicSubnet
    Tags:
      - Key: Name
        Value: App Server
```

![Conjunto de cambios: Add instancia](img/changeset-instancia.png)

![Captura 29](img/c29.png)

![Captura 30](img/c30.png)

![Captura 31](img/c31.png)

![Captura 32](img/c32.png)

![Captura 33](img/c33.png)

![Captura 34](img/c34.png)

![Captura 35](img/c35.png)

![Captura 36](img/c36.png)

![Captura 37](img/c37.png)

![Captura 38](img/c38.png)

![Captura 39](img/c39.png)

### Tarea 4: Eliminar la pila

Al eliminar la pila **`Lab`**, CloudFormation borró **todos sus recursos** en el orden correcto. La instancia quedó *terminada*.

![Captura 40](img/c40.png)

![Captura 41](img/c41.png)

![Captura 42](img/c42.png)

![Captura 43](img/c43.png)

![Captura 44](img/c44.png)

---

## ✅ Resultado

Creé, amplié en dos pasos y eliminé una infraestructura completa usando solo plantillas. Cada cambio pasó por un conjunto de cambios que pude revisar antes de aplicarlo.

## 💡 Conceptos clave

- **Infraestructura como código:** la plantilla es la fuente de verdad. Se versiona, se revisa y se puede repetir en cualquier cuenta o región.
- **Pila:** es la unidad que se crea, actualiza y elimina en conjunto.
- **Conjuntos de cambios:** muestran qué se agrega, modifica o **reemplaza** antes de ejecutar una actualización.
- **Parámetros SSM:** `AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>` evita escribir los ID de AMI a mano en la plantilla.
- **`!Ref` y `!GetAtt`:** conectan unos recursos con otros dentro de la plantilla.

## 🔗 Recursos

- [¿Qué es AWS CloudFormation?](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html)
- [Actualizar pilas con conjuntos de cambios](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-updating-stacks-changesets.html)
- [Usar parámetros públicos de Systems Manager para AMI](https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-public-parameters-ami.html)

---

⬅️ [Lab 189 · Optimizar la utilización](../../17-modulo-administracion-del-consumo-de-recursos/02-lab-189-optimizar-la-utilizacion/) · [Índice](../../README.md) · [Lab 191 · Resolución de problemas en CloudFormation](../02-lab-191-solucion-de-problemas-en-cloudformation/) ➡️
