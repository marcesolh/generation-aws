# Lab 185 · Trabajo con Amazon S3

> **AWS re/Start · Generation Chile** — Módulo 15 · Almacenamiento y archivado

| | |
|---|---|
| **Servicios** | Amazon S3, AWS IAM (usuarios, grupos y claves de acceso), Amazon SNS, Amazon EC2 |
| **Herramientas** | AWS CLI (`s3`, `s3api`), consola de AWS, `vi` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Montar un bucket de S3 **compartido** con un proveedor externo (*mediaco*) para que suba y gestione las imágenes del sitio de la cafetería, y que el administrador reciba un **correo cada vez que se agrega o borra un objeto**.

**Temas tratados**

- Usar los comandos `s3` y `s3api` de la AWS CLI
- Revisar permisos de IAM y probarlos con otro usuario
- Configurar notificaciones de eventos de S3 hacia SNS

## 🏗️ Arquitectura

1. `mediacouser` accede al bucket desde la consola.
2. `mediacouser` accede al bucket desde la CLI.
3. El bucket publica sus eventos en `s3NotificationTopic`.
4. SNS envía un correo al administrador.

![Arquitectura](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Conectarse a CLI Host y configurar la AWS CLI

![EC2](img/c1.png)

![CLI Host](img/c2.png)

![EC2 Instance Connect](img/c3.png)

![Terminal](img/c4.png)

> Omití la captura de `aws configure` porque mostraba las claves.

### Tarea 2: Crear e inicializar el bucket

```bash
aws s3 mb s3://cafe-2610 --region 'us-west-2'
aws s3 sync ~/initial-images/ s3://cafe-2610/images
aws s3 ls s3://cafe-2610/images/ --human-readable --summarize
```

![make_bucket: cafe-2610](img/c6.png)

![sync: 3 imágenes](img/c7.png)

![Total Objects: 3 · 1.1 MiB](img/c8.png)

### Tarea 3: Revisar y probar los permisos de IAM

**3.1 Grupo `mediaco`:** tiene dos políticas:
- **`IAMUserChangePassword`**: permite cambiar la propia contraseña.
- **`mediaCoPolicy`**: da acceso de lectura a los buckets y permite *get*, *put* y *delete* solo dentro de `images/`.

![Buscar IAM](img/c9.png)

![Panel de IAM](img/c10.png)

![Grupos: mediaco](img/c11.png)

![Políticas del grupo](img/c12.png)

![IAMUserChangePassword](img/c13.png)

![JSON de la política](img/c14.png)

**3.2 Usuario `mediacouser`:** hereda los permisos del grupo. Le creé una **clave de acceso** para la CLI.

![Usuarios](img/c15.png)

![mediacouser: permisos heredados](img/c16.png)

![Usuarios](img/c17.png)

![Credenciales de seguridad](img/c18.png)

![Claves de acceso (0)](img/c19.png)

![Caso de uso: CLI](img/c20.png)

![Confirmación](img/c21.png)

![Etiqueta de descripción](img/c22.png)

![Clave creada (ID oculto)](img/c23.png)

![Clave activa (ID oculto)](img/c24.png)

> Omití la captura del archivo `.csv` descargado y la de `aws configure` con las credenciales de `mediacouser`.

**3.3 Probar los permisos:** inicié sesión como `mediacouser` en una ventana de incógnito.

![Inicio de sesión de usuario de IAM](img/c25.png)

![mediacouser](img/c26.png)

![Consola como mediacouser](img/c27.png)

![Buscar S3](img/c28.png)

![Bucket cafe-2610](img/c29.png)

![Carpeta images/](img/c30.png)

![3 imágenes](img/c31.png)

| Caso | Resultado |
|---|---|
| **Ver:** abrir `Donuts.jpg` | ✅ Se abre |
| **Cargar** una imagen propia | ✅ Se carga y se abre |
| **Eliminar** `Cup-of-Hot-Chocolate.jpg` | Probé el flujo de eliminación; la consola avisa que el usuario no puede leer la configuración de versiones |
| **Cambiar los permisos** del bucket | ❌ *Acceso denegado*, como se esperaba |

![Propiedades de Donuts.jpg](img/c32.png)

![Donuts.jpg abierta](img/c33.png)

![images/](img/c34.png)

![Cargar](img/c35.png)

![Archivo agregado](img/c36.png)

![Cargando](img/c37.png)

![Carga correcta](img/c38.png)

![4 objetos](img/c39.png)

![Propiedades](img/c40.png)

![Imagen subida abierta](img/c41.png)

![images/](img/c42.png)

![Seleccionar Cup-of-Hot-Chocolate.jpg](img/c43.png)

![Eliminar objetos](img/c44.png)

![Buckets](img/c45.png)

![cafe-2610](img/c46.png)

![Permisos: acceso denegado](img/c47.png)

### Tarea 4: Configurar las notificaciones de eventos

**4.1 Tema `s3NotificationTopic`:** creé un tema **Estándar** y edité su política de acceso. La regla clave es la que **permite que S3 publique en el tema, solo si el evento viene de mi bucket**:

```json
{
  "Sid": "AllowPublishFromS3",
  "Effect": "Allow",
  "Principal": { "Service": "s3.amazonaws.com" },
  "Action": "SNS:Publish",
  "Resource": "arn:aws:sns:us-west-2:<ACCOUNT-ID>:s3NotificationTopic",
  "Condition": { "ArnLike": { "aws:SourceArn": "arn:aws:s3:*:*:cafe-2610" } }
}
```

![Buscar SNS](img/c48.png)

![Panel de SNS](img/c49.png)

![Temas (0)](img/c50.png)

![Crear tema](img/c51.png)

![Estándar: s3NotificationTopic](img/c52.png)

![Crear tema](img/c53.png)

![Tema creado](img/c54.png)

![Política de acceso por defecto](img/c55.png)

![Política por defecto](img/c56.png)

![Editar](img/c57.png)

![Editor JSON](img/c58.png)

![Nueva política](img/c59.png)

![Guardar](img/c60.png)

![Cambios guardados](img/c61.png)

Lo suscribí a mi correo (oculto en las capturas) y confirmé la suscripción:

![Suscripciones](img/c62.png)

![Crear suscripción](img/c63.png)

![Protocolo: correo electrónico](img/c64.png)

![Punto de enlace (oculto)](img/c65.png)

![Pendiente de confirmación](img/c66.png)

![Confirm subscription](img/c67.png)

![Correo de confirmación](img/c67x.png)

![Subscription confirmed](img/c68x.png)

**4.2 Configuración de notificación en el bucket:** creé el archivo `s3EventNotification.json` con `vi`. Lo que pide es avisar de las **creaciones y eliminaciones** de objetos con el prefijo `images/`:

```json
{
  "TopicConfigurations": [
    {
      "TopicArn": "arn:aws:sns:us-west-2:<ACCOUNT-ID>:s3NotificationTopic",
      "Events": ["s3:ObjectCreated:*", "s3:ObjectRemoved:*"],
      "Filter": { "Key": { "FilterRules": [ { "Name": "prefix", "Value": "images/" } ] } }
    }
  ]
}
```

```bash
aws s3api put-bucket-notification-configuration --bucket cafe-2610 \
  --notification-configuration file://s3EventNotification.json
```

![vi](img/c69x.png)

![Contenido del JSON](img/c70x.png)

![JSON guardado](img/c71x.png)

![put-bucket-notification-configuration](img/c72x.png)

Al aplicarla, S3 envió un **`s3:TestEvent`** para verificar que puede publicar en el tema:

![Correo con s3:TestEvent](img/c73x.png)

### Tarea 5: Probar las notificaciones

Configuré la CLI con las credenciales de `mediacouser` y probé cada caso:

```bash
aws s3api put-object --bucket cafe-2610 --key images/Caramel-Delight.jpg \
  --body ~/new-images/Caramel-Delight.jpg                                   # → correo
aws s3api get-object --bucket cafe-2610 --key images/Donuts.jpg Donuts.jpg  # → sin correo
aws s3api delete-object --bucket cafe-2610 --key images/Strawberry-Tarts.jpg  # → correo
aws s3api put-object-acl --bucket cafe-2610 --key images/Donuts.jpg \
  --acl public-read                                                         # → AccessDenied
```

| Operación | Notificación | Por qué |
|---|---|---|
| `put-object` | ✅ `ObjectCreated:Put` | Evento configurado |
| `get-object` | — | Una lectura no crea ni borra objetos |
| `delete-object` | ✅ `ObjectRemoved:Delete` | Evento configurado |
| `put-object-acl` | ❌ `AccessDenied` | `mediacouser` no tiene `s3:PutObjectAcl` y además *BlockPublicAcls* está activo |

![put-object](img/c76.png)

![Correo: ObjectCreated:Put](img/c77.png)

![get-object](img/c78.png)

![Correo: ObjectRemoved (Strawberry-Tarts)](img/c79.png)

![put-object-acl: AccessDenied](img/c80.png)

---

## ✅ Resultado

El bucket compartido funciona como se diseñó:
- `mediacouser` puede ver, subir y borrar imágenes, pero no cambiar permisos ni hacer públicos los objetos.
- Cada alta o baja dentro de `images/` genera un correo al administrador.

## 💡 Conceptos clave

- **`aws s3` y `aws s3api`:**
  - `s3` tiene comandos de alto nivel, como `mb`, `sync` y `ls`.
  - `s3api` da acceso 1:1 a la API, como `put-object` o `put-bucket-notification-configuration`.
- **Permisos por grupo:** se asignan políticas a un grupo, no a cada usuario, y se limitan con prefijos (`images/*`).
- **Notificaciones de eventos de S3:** pueden enviarse a SNS, SQS, Lambda o EventBridge. El tema de destino necesita una **política que permita a S3 publicar**, idealmente limitada con `aws:SourceArn`.
- **Claves de acceso:** son credenciales de larga duración. No deben publicarse nunca, y conviene rotarlas o borrarlas cuando ya no se usan.

## 🔗 Recursos

- [Notificaciones de eventos de Amazon S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html)
- [Tutorial: configurar un bucket para notificaciones (SNS)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/ways-to-add-notification-config-to-bucket.html)
- [Administrar claves de acceso de usuarios de IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html)

---

⬅️ [Lab 184 · Desafío: Amazon S3](../03-lab-184-desafio-amazon-s3/) · [Índice](../../README.md) · [Lab 186 · Monitoreo de aplicaciones e infraestructura](../../16-modulo-monitoreo-y-seguridad/01-lab-186-monitoreo-de-aplicaciones-e-infraestructura/) ➡️
