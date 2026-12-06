# Lab 187 · Trabajo con AWS CloudTrail

> **AWS re/Start · Generation Chile** — Módulo 16 · Monitoreo y seguridad

| | |
|---|---|
| **Servicios** | AWS CloudTrail, Amazon Athena, Amazon S3, Amazon EC2, AWS IAM |
| **Herramientas** | PuTTY (SSH), AWS CLI, `grep`, `python -m json.tool`, SQL, `vi`, `aureport` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

El sitio web de la cafetería fue **vulnerado**. La tarea era investigar con **CloudTrail** quién lo hizo, cuándo, desde dónde y cómo, analizando los registros con `grep`, la AWS CLI y **Athena**, y después **cerrar las brechas**.

## 🏗️ Arquitectura

![Arquitectura](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Modificar el grupo de seguridad y observar el sitio

El grupo **`WebSecurityGroup`** solo permitía HTTP (80). Le agregué **SSH (22) desde mi IP (/32)** para poder administrar la instancia.

![Captura 1](img/c1.png)

![Captura 2](img/c2.png)

![Captura 3](img/c3.png)

![Captura 4](img/c4.png)

![Captura 5](img/c5.png)

![Captura 6](img/c6.png)

![Captura 7](img/c7.png)

![Captura 8](img/c8.png)

![Captura 9](img/c9.png)

### Tarea 2: Crear un registro de CloudTrail

Creé el registro **`monitor`** con un bucket nuevo, **`monitoring2010`**, para guardar los eventos de administración:

![Captura 10](img/c10.png)

![Captura 11](img/c11.png)

![Captura 12](img/c12.png)

![Captura 13](img/c13.png)

![Captura 14](img/c14.png)

![Captura 15](img/c15.png)

![Captura 16](img/c16.png)

![Captura 17](img/c17.png)

![Captura 18](img/c18.png)

![Captura 19](img/c19.png)

Poco después, el sitio apareció **vulnerado**: la foto principal había sido reemplazada.

![Captura 20](img/c20.png)

### Tarea 3: Analizar los registros con grep y la AWS CLI

**3.1 y 3.2 Conectarme por SSH** con PuTTY y la clave `.ppk`:

![Captura 21](img/c21.png)

![Captura 22](img/c22.png)

![Captura 23](img/c23.png)

![Captura 24](img/c24.png)

![Captura 25](img/c25.png)

**3.3 Descargar los registros de CloudTrail desde S3:**

```bash
mkdir ctraillogs && cd ctraillogs
aws s3 ls
aws s3 cp s3://monitoring2010/ . --recursive
cd AWSLogs/<account-id>/CloudTrail/us-east-1/2026/10/20
gunzip *.gz
```

![Captura 26](img/c26.png)

![Captura 27](img/c27.png)

![Captura 28](img/c28.png)

![Captura 29](img/c29.png)

![Captura 30](img/c30.png)

![Captura 31](img/c31.png)

![Captura 32](img/c32.png)

**3.4 Analizar con grep:** cada archivo es JSON comprimido en una línea. Lo formateé con `python -m json.tool` y filtré campos:

```bash
for i in $(ls); do echo $i && cat $i | python -m json.tool | grep sourceIPAddress ; done
for i in $(ls); do echo $i && cat $i | python -m json.tool | grep eventName ; done
```

![Estructura de un evento de CloudTrail](img/ejemplo-evento.png)

![Captura 33](img/c33.png)

![Captura 34](img/c34.png)

![Captura 35](img/c35.png)

![Captura 36](img/c36.png)

**3.5 Comandos de CloudTrail en la AWS CLI:**

```bash
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=ConsoleLogin
aws cloudtrail lookup-events --lookup-attributes AttributeKey=ResourceType,AttributeValue=AWS::EC2::SecurityGroup ...
aws cloudtrail lookup-events ... | grep $sgId
```

No había eventos `ConsoleLogin`. En cambio, filtrando por el ID del grupo de seguridad apareció un **`AuthorizeSecurityGroupIngress`** hecho por el usuario IAM **`chaos`**.

![Captura 37](img/c37.png)

![Captura 38](img/c38.png)

![Captura 39](img/c39.png)

![Captura 40](img/c40.png)

![Captura 41](img/c41.png)

### Tarea 4: Analizar los registros con Athena

Desde **CloudTrail → Historial de eventos → Crear tabla de Athena** generé la tabla **`cloudtrail_logs_monitoring2010`**. Luego configuré `s3://monitoring2010/results/` como ubicación de los resultados de las consultas.

![Captura 42](img/c42.png)

![Captura 43](img/c43.png)

![Captura 44](img/c44.png)

![Captura 45](img/c45.png)

![Captura 46](img/c46.png)

![Captura 47](img/c47.png)

![Captura 48](img/c48.png)

![Captura 49](img/c49.png)

![Captura 50](img/c50.png)

![Captura 51](img/c51.png)

![Captura 52](img/c52.png)

![Captura 53](img/c53.png)

Fui afinando las consultas: primero `SELECT * … LIMIT 5`, después columnas concretas (`useridentity.username`, `eventtime`, `eventsource`, `eventname`, `requestparameters`) y por último la consulta general del desafío:

```sql
SELECT DISTINCT useridentity.userName, eventName, eventSource
FROM cloudtrail_logs_monitoring2010
WHERE from_iso8601_timestamp(eventtime) > date_add('day', -1, now())
ORDER BY eventSource;
```

![Captura 54](img/c54.png)

![Captura 55](img/c55.png)

![Captura 56](img/c56.png)

![Captura 57](img/c57.png)

![Captura 58](img/c58.png)

![Captura 59](img/c59.png)

![Captura 60](img/c60.png)

![Captura 61](img/c61.png)

![Captura 62](img/c62.png)

![Captura 63](img/c63.png)

![Captura 64](img/c64.png)

![Captura 65](img/c65.png)

### 🏆 Desafío: identificar al atacante

| Pregunta | Respuesta (según los registros) |
|---|---|
| ¿Quién? | Usuario IAM **`chaos`** |
| ¿Qué hizo? | **`AuthorizeSecurityGroupIngress`**: abrió el puerto 22 a `0.0.0.0/0` en `WebSecurityGroup` |
| ¿Cuándo? | **2026-10-20 11:44:03 UTC** |
| ¿Desde dónde? | `sourceIPAddress` = **34.215.162.94**, la IP pública del propio servidor web |
| ¿Cómo? | **Acceso programático**: `userAgent` = `aws-cli/1.18.147 Python/2.7.18`, no la consola |

### Tarea 5: Contener el ataque y mejorar la seguridad

**5.1 Usuarios del sistema operativo:** con `aureport --auth` y `who` encontré al usuario **`chaos-user`** conectado por SSH. No se podía borrar porque tenía una sesión activa (proceso 4052), así que primero maté el proceso y después lo eliminé:

```bash
sudo aureport --auth
who
sudo userdel -r chaos-user        # falla: process 4052
sudo kill -9 4052
sudo userdel -r chaos-user
sudo cat /etc/passwd | grep -v nologin
```

![Captura 66](img/c66.png)

![Captura 67](img/c67.png)

![Captura 68](img/c68.png)

![Captura 69](img/c69.png)

![Captura 70](img/c70.png)

![Captura 71](img/c71.png)

![Captura 72](img/c72.png)

**5.2 Endurecer SSH:** en `/etc/ssh/sshd_config` dejé **`PasswordAuthentication no`**, para que solo se pueda entrar con clave, y reinicié el servicio:

![Captura 73](img/c73.png)

![Captura 74](img/c74.png)

![Captura 75](img/c75.png)
![Captura 75b](img/c75b.png)
![Captura 76](img/c76.png)

![Captura 77](img/c77.png)

![Captura 78](img/c78.png)

![Captura 79](img/c79.png)

![Captura 80](img/c80.png)

Desde la consola **eliminé la regla SSH `0.0.0.0/0`** que había agregado el atacante, y quedó solo la mía (/32) junto a HTTP:

![Captura 81](img/c81.png)

![Captura 82](img/c82.png)

![Captura 83](img/c83.png)

![Captura 84](img/c84.png)

![Captura 85](img/c85.png)

![Captura 86](img/c86.png)

![Captura 87](img/c87.png)

![Captura 88](img/c88.png)

**5.3 Arreglar el sitio:** el atacante había dejado la imagen original como `Coffee-and-Pastries.backup`, así que la restauré:

```bash
cd /var/www/html/cafe/images/
sudo mv Coffee-and-Pastries.backup Coffee-and-Pastries.jpg
```

![Captura 89](img/c89.png)

![Captura 90](img/c90.png)

![Captura 91](img/c91.png)

**5.4 Eliminar al usuario IAM `chaos`:** primero desactivé su clave de acceso y luego lo eliminé:

![Captura 92](img/c92.png)

![Captura 93](img/c93.png)

![Captura 94](img/c94.png)

![Captura 95](img/c95.png)

![Captura 96](img/c96.png)

![Captura 97](img/c97.png)

![Captura 98](img/c98.png)

---

## ✅ Resultado

Con CloudTrail reconstruí el ataque: el usuario IAM `chaos` usó la CLI desde la propia instancia para abrir el puerto 22 al mundo, y luego entró por SSH como `chaos-user` y cambió la imagen del sitio. Después expulsé y eliminé al usuario del SO, desactivé el login con contraseña, cerré la regla abierta, restauré el sitio y eliminé al usuario IAM.

## 💡 Conceptos clave

- **CloudTrail:** registra **quién hizo qué, cuándo y desde dónde** en la API de AWS. Un *trail* guarda esos eventos de forma permanente en S3.
- **Campos clave de un evento:** `userIdentity`, `eventName`, `eventTime`, `sourceIPAddress` y `userAgent`. Este último indica si fue la consola o la CLI.
- **Herramientas de análisis:**
  - `grep` sirve para búsquedas rápidas.
  - `aws cloudtrail lookup-events` consulta los últimos 90 días.
  - **Athena** permite hacer consultas SQL sobre los registros en S3.
- **Respuesta a incidentes:** identificar, contener (cerrar sesiones y reglas), erradicar (borrar usuarios y claves), recuperar (restaurar el sitio) y endurecer (SSH solo con clave, reglas /32).

## 🔗 Recursos

- [¿Qué es AWS CloudTrail?](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)
- [Contenido de los registros de CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html)
- [Consultar registros de CloudTrail con Athena](https://docs.aws.amazon.com/athena/latest/ug/cloudtrail-logs.html)

---

⬅️ [Lab 186 · Monitoreo de aplicaciones e infraestructura](../01-lab-186-monitoreo-de-aplicaciones-e-infraestructura/) · [Índice](../../README.md) · [Lab 188 · Administración de recursos mediante etiquetado](../../17-modulo-administracion-del-consumo-de-recursos/01-lab-188-administracion-de-recursos-con-etiquetas/) ➡️
