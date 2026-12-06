# Lab 191 · Resolución de problemas en implementaciones de CloudFormation

> **AWS re/Start · Generation Chile** — Módulo 18 · Implementación automática y repetible

| | |
|---|---|
| **Servicios** | AWS CloudFormation, Amazon EC2, Amazon S3 |
| **Herramientas** | AWS CLI, JMESPath, PuTTY (SSH), `vim`, `watch`, registros de `cloud-init` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Desplegar una pila desde la **AWS CLI**, **diagnosticar por qué falla**, corregir la plantilla, **detectar desviaciones** (*drift*) hechas a mano y, en el desafío, **eliminar la pila conservando el bucket** que tenía datos.

## 🏗️ Arquitectura

Desde **CLI Host** lanzo la pila, que crea una VPC con un servidor web Apache y un bucket de S3:

![Arquitectura](img/arquitectura.png)

> Omití la captura de `aws configure` porque mostraba las claves.

---

## 🛠️ Desarrollo

### Tarea 1: Practicar consultas JMESPath

Antes de usar `--query` en la CLI, practiqué en [jmespath.org](https://jmespath.org):
- seleccionar un elemento: `desserts[1]`;
- proyectar campos: `desserts[*].name`;
- filtrar: `desserts[?name=='Carrot cake']`;
- filtrar recursos de una pila: `StackResources[?ResourceType == 'AWS::EC2::Instance'].LogicalResourceId`.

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

### Tarea 2: Primer despliegue (y primer fallo)

Me conecté a **CLI Host**, revisé la plantilla `template1.yaml` y creé la pila:

![Captura 12](img/c12.png)

![Captura 13](img/c13.png)

![Captura 14](img/c14.png)

![Captura 15](img/c15.png)

![Captura 16](img/c16.png)

![Captura 17](img/c17.png)
![Captura 19](img/c19.png)

![Captura 20](img/c20.png)

![Captura 21](img/c21.png)

![Captura 22](img/c22.png)

![Captura 23](img/c23.png)

```bash
aws cloudformation create-stack --stack-name myStack \
  --template-body file://template1.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameters ParameterKey=KeyName,ParameterValue=vockey

watch -n 5 -d aws cloudformation describe-stack-resources --stack-name myStack \
  --query 'StackResources[*].[ResourceType,ResourceStatus]' --output table
```

![Captura 24](img/c24.png)

![Captura 25](img/c25.png)

![Captura 26](img/c26.png)

![Captura 27](img/c27.png)

![Captura 28](img/c28.png)

![Captura 29](img/c29.png)

La pila terminó en **`ROLLBACK_COMPLETE`**. Busqué el evento que falló:

```bash
aws cloudformation describe-stack-events --stack-name myStack \
  --query "StackEvents[?ResourceStatus == 'CREATE_FAILED']"
```

> **Problema:** `WaitCondition timed out. Received 0 conditions when expecting 1`. El **WaitCondition** espera una señal de la instancia (`cfn-signal`) cuando termina su script de *user data*, y esa señal nunca llegó.

![Captura 30](img/c30.png)

![Captura 31](img/c31.png)

![Captura 32](img/c32.png)

![Captura 33](img/c33.png)

![Captura 34](img/c34.png)

Para investigar, volví a crear la pila con **`--on-failure DO_NOTHING`**. Así la instancia no se elimina con el rollback y puedo revisarla:

![Captura 35](img/c35.png)

![Captura 36](img/c36.png)

![Captura 37](img/c37.png)

![Captura 38](img/c38.png)

![Captura 39](img/c39.png)

![Captura 40](img/c40.png)

![Captura 41](img/c41.png)

![Captura 42](img/c42.png)

![Captura 43](img/c43.png)

![Captura 44](img/c44.png)

Entré por SSH al servidor web y leí el log de *cloud-init*. Sin `sudo` el sistema denegó el acceso; con `sudo` apareció la causa:

```text
+ yum install -y http
No package http available.
Error: Nothing to do
... Failed running /var/lib/cloud/instance/scripts/part-001
```

> **Causa:** en el *user data* de la plantilla decía **`http`** en lugar de **`httpd`**. Como el script falló, nunca llegó a ejecutar `cfn-signal`.

![Captura 45](img/c45.png)

![Captura 46](img/c46.png)

![Captura 47](img/c47.png)

![Captura 48](img/c48.png)

![Captura 49](img/c49.png)

**Solución:** corregí la plantilla con `vim` (`yum install -y httpd`, `systemctl enable httpd`, `systemctl start httpd`), eliminé la pila y la creé de nuevo:

![Captura 50](img/c50.png)

![Captura 51](img/c51.png)

![Captura 52](img/c52.png)

![Captura 53](img/c53.png)

![Captura 54](img/c54.png)

![Captura 55](img/c55.png)

![Captura 56](img/c56.png)

![Captura 57](img/c57.png)

![Captura 58](img/c58.png)

![Captura 59](img/c59.png)

![Captura 60](img/c60.png)

![Captura 61](img/c61.png)

![Captura 62](img/c62.png)

✅ **`CREATE_COMPLETE`**: la página respondió *"Hello from your web server!"*:

![Captura 63](img/c63.png)

### Tarea 3: Detectar desviaciones (*drift*)

**Cambié a mano**, desde la consola, la regla SSH del grupo de seguridad para que el origen fuera *Mi IP*, y subí un archivo al bucket de la pila:

![Captura 64](img/c64.png)

![Captura 65](img/c65.png)

![Captura 66](img/c66.png)

![Captura 67](img/c67.png)

![Captura 68](img/c68.png)

![Captura 69](img/c69.png)

![Captura 70](img/c70.png)

![Captura 71](img/c71.png)

![Captura 72](img/c72.png)

![Captura 73](img/c73.png)

![Captura 74](img/c74.png)

![Captura 75](img/c75.png)

![Captura 76](img/c76.png)

Luego pedí a CloudFormation que comparara el estado real con la plantilla:

```bash
aws cloudformation detect-stack-drift --stack-name myStack
aws cloudformation describe-stack-drift-detection-status --stack-drift-detection-id <id>
aws cloudformation describe-stack-resources --stack-name myStack \
  --query 'StackResources[*].[ResourceType,ResourceStatus,DriftInformation.StackResourceDriftStatus]' --output table
```

El resultado fue **`DRIFTED`**, con 1 recurso desviado: el **SecurityGroup** aparece como **`MODIFIED`** y el resto `IN_SYNC` o `NOT_CHECKED`.

![Captura 77](img/c77.png)

![Captura 78](img/c78.png)

![Captura 79](img/c79.png)

![Captura 80](img/c80.png)

![Captura 81](img/c81.png)

![Captura 82](img/c82.png)

Un `update-stack` con la misma plantilla responde *"No updates are to be performed"*: CloudFormation **no corrige solo** una desviación hecha fuera de la plantilla.

![Captura 83](img/c83.png)

### 🏆 Desafío: eliminar la pila conservando el bucket

Un `delete-stack` normal deja la pila en **`DELETE_FAILED`**, porque el bucket **no está vacío** (contiene `myfile`):

![Captura 84](img/c84.png)

![Captura 85](img/c85.png)

![Captura 86](img/c86.png)

![Captura 87](img/c87.png)

![Captura 88](img/c88.png)

![Captura 89](img/c89.png)

![Captura 90](img/c90.png)

Con la pila en `DELETE_FAILED` ya se puede pedir que **conserve** el recurso:

```bash
aws cloudformation describe-stack-resources --stack-name myStack \
  --query "StackResources[?ResourceType=='AWS::S3::Bucket'].LogicalResourceId" --output text   # MyBucket
aws cloudformation delete-stack --stack-name myStack --retain-resources MyBucket
```

✅ La pila se eliminó (*Stack with id myStack does not exist*) y el **bucket siguió existiendo** con su archivo:

![Captura 91](img/c91.png)

![Captura 92](img/c92.png)

![Captura 93](img/c93.png)

![Captura 94](img/c94.png)

> **Aprendizaje:** al principio probé `--retain-resources` directamente, y AWS respondió que esa opción solo se acepta cuando la pila está en **`DELETE_FAILED`**. También lo había lanzado por error contra la **pila base del laboratorio** (la que empieza con `c222938…`), que pasó a `DELETE_IN_PROGRESS`. Conviene verificar siempre **el nombre o ARN de la pila** antes de un `delete-stack`.

![Captura 95](img/c95.png)

![Captura 96](img/c96.png)

![Captura 97](img/c97.png)

![Captura 98](img/c98.png)

---

## ✅ Resultado

Encontré la causa de un despliegue fallido siguiendo la cadena *evento de CloudFormation → instancia → log de cloud-init → error de tipeo en la plantilla*. Además detecté una desviación manual y eliminé una pila conservando un recurso con datos.

## 💡 Conceptos clave

- **`--on-failure DO_NOTHING`:** evita el rollback para poder revisar los recursos que fallaron.
- **WaitCondition y `cfn-signal`:** permiten que la pila espere a que el software de la instancia quede listo. Si el *user data* falla, la señal no llega y la pila vence por tiempo de espera.
- **`/var/log/cloud-init-output.log`:** es el primer lugar donde mirar cuando falla el *user data*. Se necesita `sudo` para leerlo.
- **Desviación (*drift*):** la detección compara el estado real con la plantilla. Los cambios manuales rompen la idea de la infraestructura como código.
- **`--retain-resources`:** solo funciona con la pila en `DELETE_FAILED`. Otra opción es declarar `DeletionPolicy: Retain` en la plantilla.

## 🔗 Recursos

- [Solución de problemas de CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/troubleshooting.html)
- [Detectar desviaciones en pilas](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-stack-drift.html)
- [Atributo DeletionPolicy](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-attribute-deletionpolicy.html)
- [JMESPath](https://jmespath.org/tutorial.html)

---

⬅️ [Lab 190 · Automatización con CloudFormation](../01-lab-190-automatizacion-con-cloudformation/) · [Índice](../../README.md) · [Lab 192 · Desafío: CloudFormation](../03-lab-192-desafio-cloudformation/) ➡️
