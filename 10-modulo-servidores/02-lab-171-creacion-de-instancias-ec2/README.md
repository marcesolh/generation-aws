# Lab 171 · Creación de instancias de Amazon EC2

> **AWS re/Start · Generation Chile** — Módulo 10 · Servidores

| | |
|---|---|
| **Servicios** | Amazon EC2, EC2 Instance Connect, AWS Systems Manager (Parameter Store), AWS IAM |
| **Herramientas** | Consola de AWS, AWS CLI, script de datos de usuario |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Lanzar una instancia EC2 desde la consola para usarla como **host bastión** y, desde ella, lanzar una segunda instancia (un servidor web) **solo con comandos de la AWS CLI**.

**Temas tratados**

- Lanzar una instancia EC2 con la consola de administración
- Conectarse a la instancia con EC2 Instance Connect
- Lanzar una instancia EC2 con la AWS CLI
- Desafíos: solucionar problemas de conexión y de un servidor web mal configurado

## 🏗️ Arquitectura

Me conecto al host bastión con EC2 Instance Connect y, desde ahí, lanzo el servidor web con la AWS CLI. Ambas instancias quedan en la subred pública de la VPC del laboratorio.

![Diagrama de arquitectura](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Lanzar el host bastión desde la consola

1. Abrí **EC2** y elegí **Lanzar la instancia**.

   ![Buscar EC2](img/c1.png)

   ![Lanzar la instancia](img/c2.png)

2. Configuré la instancia:

   | Opción | Valor |
   |---|---|
   | Nombre | `Bastion host` |
   | AMI | Amazon Linux (Inicio rápido) |
   | Tipo de instancia | `t3.micro` |
   | Par de claves | Continuar sin un par de claves |
   | VPC / Subred | `Lab VPC` / `Public Subnet` |
   | IP pública automática | Habilitar |
   | Grupo de seguridad | Nuevo: `Bastion security group` — *Permit SSH connections* |
   | Perfil de instancia de IAM | `Bastion-Role` |

   ![Nombre](img/c3.png)

   ![AMI](img/c4.png)

   ![Tipo de instancia](img/c5.png)

   ![Sin par de claves](img/c6.png)

   ![Configuración de red](img/c7.png)

   ![Perfil de IAM Bastion-Role](img/c8.png)

   > El rol **`Bastion-Role`** le da permiso a la instancia para llamar a la API de EC2. Sin él, los comandos de la AWS CLI de la Tarea 3 fallarían por falta de permisos.

3. Elegí **Lanzar instancia** y luego **Ver todas las instancias**.

   ![Lanzar instancia](img/c9.png)

   ![Lanzamiento correcto](img/c10.png)

   ![Bastion host en ejecución](img/c11.png)

### Tarea 2: Conectarse al host bastión

Seleccioné **Bastion host → Conectar → EC2 Instance Connect → Conectar**. Se abrió una terminal en el navegador, sin par de claves.

![EC2 Instance Connect](img/c12.png)

![Terminal del bastión](img/c13.png)

### Tarea 3: Lanzar el servidor web con la AWS CLI

Para lanzar una instancia por CLI hay que indicar todos los parámetros. Los fui obteniendo con comandos y guardando en variables.

**Paso 1: obtener la AMI más reciente**

```bash
#Set the Region
AZ=`curl -s http://169.254.169.254/latest/meta-data/placement/availability-zone`
export AWS_DEFAULT_REGION=${AZ::-1}
#Retrieve latest Linux AMI
AMI=$(aws ssm get-parameters --names /aws/service/ami-amazon-linux-latest/amzn2-ami-hvm-x86_64-gp2 --query 'Parameters[0].[Value]' --output text)
echo $AMI
```

![ID de la AMI](img/c14.png)

> El script consulta los **metadatos de la instancia** para saber la región y pide el ID de la AMI más reciente al **almacén de parámetros de Systems Manager**. En mi terminal apareció el aviso `substring expression < 0`: la consulta de metadatos no devolvió la zona (probablemente porque la instancia exige IMDSv2, que pide un token). Aun así, el comando obtuvo el ID de la AMI.

**Paso 2: obtener la subred pública**

```bash
SUBNET=$(aws ec2 describe-subnets --filters 'Name=tag:Name,Values=Public Subnet' --query Subnets[].SubnetId --output text)
echo $SUBNET
```

![ID de la subred](img/c15.png)

**Paso 3: obtener el grupo de seguridad web**

```bash
SG=$(aws ec2 describe-security-groups --filters Name=group-name,Values=WebSecurityGroup --query SecurityGroups[].GroupId --output text)
echo $SG
```

![ID del grupo de seguridad](img/c16.png)

**Paso 4: descargar el script de datos de usuario**

```bash
wget https://aws-tc-largeobjects.s3.us-west-2.amazonaws.com/CUR-TF-100-RSJAWS-1-23732/171-lab-JAWS-create-ec2/s3/UserData.txt
cat UserData.txt
```

El script instala Apache, lo activa y descarga e instala una aplicación web (un dashboard).

![Descargar UserData.txt](img/c17.png)

![Contenido del script](img/c18.png)

![Contenido del script](img/c19.png)

**Paso 5: lanzar la instancia**

```bash
INSTANCE=$(\
aws ec2 run-instances \
--image-id $AMI \
--subnet-id $SUBNET \
--security-group-ids $SG \
--user-data file:///home/ec2-user/UserData.txt \
--instance-type t3.micro \
--tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=Web Server}]' \
--query 'Instances[*].InstanceId' \
--output text \
)
echo $INSTANCE
```

![run-instances](img/c20.png)

**Paso 6: esperar a que esté en ejecución**

```bash
aws ec2 describe-instances --instance-ids $INSTANCE
aws ec2 describe-instances --instance-ids $INSTANCE --query 'Reservations[].Instances[].State.Name' --output text
```

El primer comando devuelve toda la información en JSON; el segundo, con `--query`, muestra solo el estado: **`running`**.

![describe-instances](img/c21.png)

![Estado running](img/c22.png)

**Paso 7: probar el servidor web**

```bash
aws ec2 describe-instances --instance-ids $INSTANCE --query Reservations[].Instances[].PublicDnsName --output text
```

Abrí el nombre DNS público en el navegador y cargó la aplicación web. En la consola aparecía la nueva instancia **Web Server**.

![DNS público](img/c23.png)

![Aplicación web funcionando](img/c24.png)

![Instancias en la consola](img/c25.png)

> **¿Cuándo usar cada método?** La consola, para una instancia rápida o temporal. Un script con la AWS CLI, para crear instancias de forma repetible. AWS CloudFormation, para lanzar varios recursos relacionados en conjunto.

---

### Desafío opcional 1: conectarse a una instancia mal configurada

1. Intenté conectarme a **Misconfigured Web Server** con EC2 Instance Connect y falló: *Failed to connect to your instance*.

   ![Misconfigured Web Server](img/c26.png)

   ![Error de conexión](img/c26b.png)

2. **Diagnóstico:** revisé su grupo de seguridad, **Challenge-SG**. Solo permitía HTTP (puerto 80); **no tenía una regla para SSH (puerto 22)**, que es el puerto que usa EC2 Instance Connect.

   ![Grupo de seguridad Challenge-SG](img/c27.png)

3. **Solución:** agregué una regla de entrada **SSH, puerto 22**, y guardé.

   ![Agregar regla SSH](img/c28.png)

   ![Reglas guardadas](img/c29.png)

4. Al volver a conectar, la sesión se abrió correctamente.

   ![Conectar de nuevo](img/c30.png)

   ![Conexión exitosa](img/c31.png)

### Desafío opcional 2: arreglar el servidor web

1. Al abrir la IP pública de **Misconfigured Web Server** en el navegador, la conexión fue **rechazada**.

   ![Sitio inaccesible](img/c33.png)

2. **Diagnóstico y solución:** la instancia respondía (ya me había conectado a ella), así que el problema estaba en el servicio web: Apache (`httpd`) no estaba en ejecución. Desde la terminal de la instancia lo inicié y lo dejé habilitado para que arranque solo:

   ```bash
   sudo systemctl start httpd
   sudo systemctl enable httpd
   sudo systemctl status httpd
   ```

   ![httpd activo](img/c34.png)

3. Al recargar, apareció la página de prueba de Apache.

   ![Página de prueba de Apache](img/c35.png)

---

## ✅ Resultado

Lancé un host bastión desde la consola, me conecté con EC2 Instance Connect y, desde él, lancé un servidor web con un solo comando de la AWS CLI usando parámetros obtenidos de forma automática. En los desafíos corregí un grupo de seguridad sin SSH y un servidor web con Apache detenido.

## 💡 Conceptos clave

- **Host bastión:** instancia intermedia desde la que se administran otros recursos.
- **Perfil de instancia (rol de IAM):** da permisos a la instancia sin guardar claves de acceso en ella.
- **`aws ec2 run-instances`:** lanza instancias por código, lo que permite automatizar y repetir el proceso sin errores manuales.
- **`--query` y `--output text`:** filtran la respuesta de la CLI para guardar solo el dato necesario en una variable.
- **Diagnóstico por capas:** si no hay conexión, revisar primero la red (grupo de seguridad y puertos); si hay red pero no hay servicio, revisar la aplicación (`systemctl status`).

## 🔗 Recursos

- [Lanzar una instancia](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/LaunchingAndUsingInstances.html)
- [Conectarse con EC2 Instance Connect](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-linux-inst-eic.html)
- [Datos de usuario y scripts de shell](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html)
- [AWS CLI · `run-instances`](https://docs.aws.amazon.com/cli/latest/reference/ec2/run-instances.html)

---

⬅️ [Lab 170 · Sitio web estático](../01-lab-170-sitio-web-estatico/) · [Índice](../../README.md) · [Lab 172 · Ejercicio de instancia EC2](../03-lab-172-ejercicio-de-instancia-ec2/) ➡️
