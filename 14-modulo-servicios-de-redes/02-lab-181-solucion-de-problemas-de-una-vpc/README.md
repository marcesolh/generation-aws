# Lab 181 · Solución de problemas de una VPC

> **AWS re/Start · Generation Chile** — Módulo 14 · Servicios de redes de AWS

| | |
|---|---|
| **Servicios** | Amazon VPC (registros de flujo, tablas de enrutamiento, ACL de red), Amazon EC2, Amazon S3 |
| **Herramientas** | AWS CLI, EC2 Instance Connect, `nmap`, `grep`, `date` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Diagnosticar por qué no se puede acceder al servidor web de la cafetería, trabajando **solo con la AWS CLI**, y luego analizar los **registros de flujo de VPC** para encontrar el rastro de las conexiones rechazadas.

**Temas tratados**

- Crear registros de flujo de VPC con destino en S3
- Solucionar problemas de configuración de una VPC (rutas y ACL de red)
- Analizar los registros de flujo con herramientas de línea de comandos

## 🏗️ Arquitectura

El servidor web está en la subred pública de **VPC1** (10.0.0.0/16). Desde **CLI Host**, en **VPC2** (192.168.0.0/16), ejecuto los comandos de diagnóstico. Los números del diagrama marcan el orden de trabajo:

1. Crear el bucket de S3.
2. Crear el registro de flujo.
3. Corregir la VPC.
4. Analizar los registros.

![Arquitectura](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Conectarse a CLI Host y configurar la AWS CLI

![EC2](img/c1.png)

![Instancias: Cafe Web Server, Private Host, CLI Host, NAT Instance](img/c2.png)

![CLI Host](img/c3.png)

![EC2 Instance Connect](img/c4.png)

![Terminal](img/c5.png)

![aws configure (claves ocultas)](img/c6.png)

### Tarea 2: Crear los registros de flujo de VPC

Los **registros de flujo** capturan metadatos de cada conexión IP: origen, destino, puertos y si fue aceptada o rechazada. Los envié a un bucket de S3.

```bash
aws s3api create-bucket --bucket flowlog121345 --region 'us-west-2' \
  --create-bucket-configuration LocationConstraint='us-west-2'

aws ec2 describe-vpcs --query 'Vpcs[*].[VpcId,Tags[?Key==`Name`].Value,CidrBlock]' \
  --filters "Name=tag:Name,Values='VPC1'"

aws ec2 create-flow-logs --resource-type VPC --resource-ids <VPC1 ID> \
  --traffic-type ALL --log-destination-type s3 \
  --log-destination arn:aws:s3:::flowlog121345

aws ec2 describe-flow-logs
```

![Bucket creado](img/c7.png)

![ID de VPC1](img/c8.png)

![create-flow-logs](img/c9.png)

![Registro de flujo ACTIVE](img/c10.png)

### Tarea 3: Solucionar los problemas de la VPC

El sitio web no cargaba: el navegador agotaba el tiempo de espera.

![No se puede acceder al sitio](img/c11.png)

Revisé la instancia con `describe-instances`. Está **running**, tiene IP privada 10.0.1.17 y usa el grupo `WebSecurityGroup`:

```bash
aws ec2 describe-instances --filter "Name=ip-address,Values='<WebServerIP>'" \
  --query 'Reservations[*].Instances[*].[State,PrivateIpAddress,InstanceId,SecurityGroups,SubnetId,KeyName]'
```

![describe-instances](img/c12.png)

![Salida completa](img/c13.png)

![Consulta filtrada](img/c14.png)

EC2 Instance Connect tampoco lograba conectarse:

![Cafe Web Server](img/c15.png)

![Conectar](img/c16.png)

![Error de conexión](img/c17.png)

#### 🔍 Desafío n.º 1: el sitio web no carga

**Paso 1: `nmap`.** Instalé `nmap` en CLI Host.

![Instalar nmap](img/c18.png)

![nmap instalado](img/c19.png)

> **Tropiezo:** ejecuté `nmap` contra el **nombre del bucket** (`flowlog121345`) en lugar de la IP del servidor web. Por eso no se resolvió ningún objetivo. El comando correcto es `nmap <WebServerIP>`.
>
> ![nmap con el objetivo equivocado](img/c20.png)

**Paso 2: grupo de seguridad.** El grupo `WebSecurityGroup` permite **HTTP (80)** y **SSH (22)** desde 0.0.0.0/0, así que el problema no estaba ahí.

```bash
aws ec2 describe-security-groups --group-ids '<WebServerSgId>'
```

![Todos los grupos](img/c21.png)

![Reglas 80 y 22](img/c22.png)

![describe-security-groups --group-ids](img/c23.png)

![Entrada 80 y 22 desde 0.0.0.0/0](img/c24.png)

> **Tropiezo:** escribí `describe-instances` sin el prefijo `aws ec2` y obtuve *command not found*.
>
> ![command not found](img/c25.png)

**Paso 3: tabla de enrutamiento.** Este era el problema: la tabla de la subred "pública" **solo tenía la ruta local**, sin ninguna ruta hacia el gateway de internet.

```bash
aws ec2 describe-route-tables --route-table-ids '<VPC1PubRouteTableId>' \
  --filter "Name=association.subnet-id,Values='<VPC1PubSubnetID>'"
```

![Todas las tablas](img/c26.png)

![Tablas de VPC1 y VPC2](img/c27.png)

![Tabla de la subred pública](img/c28.png)

![Solo ruta local 10.0.0.0/16](img/c29.png)

**Solución:** agregué la ruta por defecto hacia el IGW.

```bash
aws ec2 create-route --route-table-id '<VPC1PubRouteTableId>' \
  --gateway-id '<VPC1GatewayId>' --destination-cidr-block '0.0.0.0/0'
```

![create-route: Return true](img/c30.png)

✅ Después de eso, el sitio respondió **"Hello From Your Web Server!"**:

![Hello From Your Web Server!](img/c31.png)

#### 🔍 Desafío n.º 2: SSH sigue fallando

La web ya funcionaba, pero EC2 Instance Connect seguía sin conectar. El grupo de seguridad permitía el puerto 22, así que revisé la **ACL de red** de la subred:

```bash
aws ec2 describe-network-acls \
  --filter "Name=association.subnet-id,Values='<VPC1PubSubnetID>'" \
  --query 'NetworkAcls[*].[NetworkAclId,Entries]'
```

![describe-network-acls](img/c32.png)

![Regla 40: deny TCP 22](img/c33.png)

La ACL tenía una regla de entrada **número 40 que denegaba TCP 22**. Como las ACL se evalúan **en orden de número**, esa regla se aplica antes que la regla 100, que permite todo.

**Solución:** borré la regla 40.

```bash
aws ec2 delete-network-acl-entry --network-acl-id '<acl-id>' --ingress --rule-number 40
```

![delete-network-acl-entry](img/c34.png)

✅ Volví a conectarme y el prompt mostró **`ec2-user@web-server`**:

![Cafe Web Server](img/c35.png)

![Conectar](img/c36.png)

![Conectado a web-server](img/c37.png)

### Tarea 4: Analizar los registros de flujo

**4.1 Descargar y descomprimir**

```bash
mkdir flowlogs && cd flowlogs
aws s3 ls
aws s3 cp s3://flowlog121345/ . --recursive
cd AWSLogs/<account-id>/vpcflowlogs/us-west-2/2026/10/14
gunzip *.gz
```

![mkdir](img/c38.png)

![cd](img/c39.png)

![aws s3 ls](img/c40.png)

![Descarga recursiva](img/c41.png)

![Descarga completa](img/c42.png)

![Archivos .gz](img/c43.png)

![gunzip](img/c44.png)

![Archivos .log](img/c45.png)

**4.2 Analizar**

Cada línea sigue el formato `version account-id interface-id srcaddr dstaddr srcport dstport protocol packets bytes start end action log-status`.

![head: estructura del registro](img/c46.png)

```bash
grep -rn REJECT .            # todos los rechazos
grep -rn REJECT . | wc -l    # 1379 líneas
grep -rn 22 . | grep REJECT  # rechazos con "22" en la línea
```

![grep REJECT](img/c47.png)

![wc -l](img/c48.png)

![1379 rechazos](img/c49.png)

![grep 22 + REJECT](img/c50.png)

Obtuve mi IP pública con el truco de la guía: agregar una regla con el origen *Mi IP* en el grupo de seguridad, copiar la IP y **cancelar** sin guardar.

![EC2](img/c51.png)

![Panel de EC2](img/c52.png)

![Grupos de seguridad: WebSecurityGroup](img/c53.png)

![Editar reglas de entrada](img/c54.png)

![Origen: Mi IP (oculta)](img/c55.png)

Luego filtré los registros por esa IP:

```bash
grep -rn 22 . | grep REJECT | grep <mi IP>
```

![Un solo resultado](img/c56.png)

> **Observación:** el filtro devolvió **una sola línea**, y su puerto de destino era **443**, no 22. El "22" coincidió con un número dentro de la marca de tiempo. Mis intentos SSH no aparecen con mi IP porque **EC2 Instance Connect no se conecta desde mi equipo**: lo hace desde las IP del servicio de AWS. Para encontrarlos habría que filtrar por el puerto de destino (séptima columna, `dstport` = 22) y no por mi IP. Esa línea 443 probablemente es el navegador intentando HTTPS mientras no había ruta a internet.

Confirmé que la interfaz de red de los registros (`eni-00185d76d6dec9764`) es la del servidor web:

```bash
aws ec2 describe-network-interfaces \
  --filters "Name=association.public-ip,Values='<WebServerIP>'" \
  --query 'NetworkInterfaces[*].[NetworkInterfaceId,Association.PublicIp]'
```

![Misma ENI](img/c57.png)

Por último convertí las marcas de tiempo Unix a fechas legibles:

```bash
date -d @1792002201   # Wed Oct 14 18:23:21 UTC 2026
date -d @1792002230   # Wed Oct 14 18:23:50 UTC 2026
date                  # hora actual, para comparar
```

![Inicio del evento](img/c58.png)

![Fin del evento](img/c59.png)

![Hora actual](img/c60.png)

---

## ✅ Resultado

Encontré y corregí los dos problemas que bloqueaban el servidor web usando solo la AWS CLI:

| # | Síntoma | Causa | Solución |
|---|---|---|---|
| 1 | La web no carga (timeout) | La tabla de rutas de la subred pública no tenía `0.0.0.0/0 → IGW` | `create-route` |
| 2 | SSH falla | Regla 40 de la ACL de red que denegaba TCP 22 | `delete-network-acl-entry` |

También activé los registros de flujo y los analicé con `grep`. Ahí aprendí que para encontrar un evento conviene filtrar por la **columna** correcta (puerto o IP) y no por texto suelto.

## 💡 Conceptos clave

- **Orden de diagnóstico de red:** instancia → grupo de seguridad → tabla de enrutamiento → ACL de red.
- **Grupo de seguridad y ACL de red:**
  - El grupo de seguridad actúa sobre la instancia, es *stateful* y solo tiene reglas *allow*.
  - La ACL de red actúa sobre la subred, es *stateless*, tiene reglas *allow* y *deny*, y se evalúa por número de regla, de menor a mayor.
- **Subred pública:** necesita una ruta 0.0.0.0/0 hacia un IGW. Que su nombre diga "pública" no basta.
- **Registros de flujo de VPC:** registran metadatos de las conexiones, no su contenido. Pueden enviarse a S3 o a CloudWatch Logs, y a gran escala se consultan mejor con Amazon Athena.
- **Marcas de tiempo Unix:** se convierten con `date -d @<epoch>`.

## 🔗 Recursos

- [Registros de flujo de VPC](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html)
- [Registros de flujo: registros y campos](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html)
- [ACL de red](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)
- [Consultar registros de flujo con Amazon Athena](https://docs.aws.amazon.com/athena/latest/ug/vpc-flow-logs.html)

---

⬅️ [Lab 180 · Configuración de Amazon VPC](../01-lab-180-configuracion-de-amazon-vpc/) · [Índice](../../README.md) · [Lab 182 · Trabajo con Amazon EBS](../../15-modulo-almacenamiento-y-archivado/01-lab-182-trabajo-con-amazon-ebs/) ➡️
