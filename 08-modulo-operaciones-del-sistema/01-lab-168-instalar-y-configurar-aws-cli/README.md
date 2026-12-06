# Lab 168 · Instalar y configurar la AWS CLI

> **AWS re/Start · Generation Chile** — Módulo 08 · Operaciones del sistema

| | |
|---|---|
| **Servicios** | Amazon EC2, AWS IAM |
| **Herramientas** | PuTTY (SSH), `curl`, `unzip`, AWS CLI v2 |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Instalar la **AWS CLI v2** en una instancia EC2 que no la trae, conectarla a la cuenta con una clave de acceso y usarla para consultar **IAM**. En el desafío, descargar la política `lab_policy` en JSON **sin usar la consola**.

## 🏗️ Arquitectura

![Usuario → SSH → instancia EC2 con AWS CLI → IAM](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Conectarse a la instancia por SSH

Me conecté con PuTTY usando la clave `labsuser.ppk` como `ec2-user`:

![Captura 2](img/c2.png)

### Tarea 2: Instalar la AWS CLI

```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip -u awscliv2.zip
sudo ./aws/install
aws --version
aws help
```

![Captura 3](img/c3.png)

![Captura 4](img/c4.png)

![Captura 5](img/c5.png)

![Captura 6](img/c6.png)

La instalación quedó lista (`aws-cli/2.x`), y `aws help` mostró la ayuda, con opciones globales como `--output`, `--query` y `--profile`:

![Captura 7](img/c7.png)

![Captura 8](img/c8.png)

### Tarea 3: Revisar IAM en la consola

En **IAM → Usuarios → awsstudent** revisé la política **`lab_policy`** en formato JSON y vi que el usuario tiene claves de acceso asociadas:

![Captura 9](img/c9.png)

![Captura 10](img/c10.png)

![Captura 11](img/c11.png)

### Tarea 4: Configurar la AWS CLI

```bash
aws configure
# AWS Access Key ID:     <AccessKey del panel Details>
# AWS Secret Access Key: <SecretKey del panel Details>
# Default region name:   us-west-2
# Default output format: json
```

![Captura 13](img/c13.png)
![Captura 15](img/c15.png)

> 🔒 Tapé las claves en las capturas y dejé fuera las que las mostraban completas (el panel *Credentials* y la línea de `aws configure`). Aunque sean temporales de laboratorio, **una clave secreta nunca debe publicarse**.

### Tarea 5: Consultar IAM desde la CLI

```bash
aws iam list-users
```

![Captura 16](img/c16.png)

![Captura 17](img/c17.png)

### 🏆 Desafío: descargar `lab_policy` sin usar la consola

Primero listé solo las políticas **administradas por el cliente** (`--scope Local`) para obtener el **ARN** y la versión por defecto (`v1`):

```bash
aws iam list-policies --scope Local
```

![Captura 18](img/c18.png)

![Captura 19](img/c19.png)

Después pedí esa versión y guardé la salida en un archivo con `>`:

```bash
aws iam get-policy-version \
  --policy-arn arn:aws:iam::<id-de-cuenta>:policy/lab_policy \
  --version-id v1 > lab_policy.json
ls   # awscliv2.zip  aws  lab_policy.json
```

![Captura 20](img/c20.png)

---

## ✅ Resultado

Instalé la AWS CLI en la instancia, la configuré con una clave de acceso y la región, y obtuve desde la terminal la misma política JSON que muestra la consola.

## 💡 Conceptos clave

- **Consola y CLI:** la consola usa usuario y contraseña. La CLI usa un **Access Key ID** y una **Secret Access Key**.
- **`aws configure`:** guarda las credenciales en `~/.aws/credentials` y la región y el formato en `~/.aws/config`.
- **Política administrada por el cliente:** con `--scope Local` se filtran solo las políticas creadas en la cuenta.
- **Versiones de una política:** `get-policy` entrega los metadatos, y `get-policy-version` entrega el documento JSON real.
- **Redirección (`>`):** guarda la salida de un comando en un archivo.

## 🔗 Recursos

- [Instalar o actualizar la AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- [Configurar la AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html)
- [Referencia de comandos: aws iam](https://docs.aws.amazon.com/cli/latest/reference/iam/)

---

[Índice](../../README.md) · [Lab 169 · Uso de AWS Systems Manager](../../09-modulo-herramientas-de-automatizacion/01-lab-169-aws-systems-manager/) ➡️
