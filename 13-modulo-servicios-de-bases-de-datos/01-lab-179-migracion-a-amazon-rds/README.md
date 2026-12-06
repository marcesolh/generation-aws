# Lab 179 · Migración a Amazon RDS

> **AWS re/Start · Generation Chile** — Módulo 13 · Servicios de bases de datos de AWS

| | |
|---|---|
| **Servicios** | Amazon RDS (MariaDB), Amazon EC2, Amazon VPC, AWS Systems Manager (Parameter Store), Amazon CloudWatch |
| **Herramientas** | AWS CLI, EC2 Instance Connect, `mysqldump`, cliente `mysql` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Sacar la base de datos de la aplicación web de la cafetería de la instancia EC2 y llevarla a una instancia **MariaDB de Amazon RDS**, completamente administrada.

**Temas tratados**

- Crear una instancia de Amazon RDS con la **AWS CLI**
- Migrar los datos desde MariaDB en EC2 hacia RDS
- Supervisar la instancia con métricas de **CloudWatch**

## 🏗️ Arquitectura

**Antes:** la aplicación y la base de datos `cafe_db` comparten la instancia `CafeInstance` (LAMP) en la subred pública.

![Arquitectura inicial](img/arquitectura-inicial.png)

**Después:** la base de datos pasa a `CafeDBInstance` (RDS), en dos subredes privadas de distintas zonas de disponibilidad y protegida por su propio grupo de seguridad.

![Arquitectura final](img/arquitectura-final.png)

| Componente | Valor |
|---|---|
| VPC | `Cafe VPC` · 10.200.0.0/20 |
| Subred pública 1 | 10.200.0.0/24 (CafeInstance y CLI Host) |
| Subred privada 1 de CafeDB | 10.200.2.0/23 · us-west-2a |
| Subred privada 2 de CafeDB | 10.200.10.0/23 · us-west-2b |
| Grupo de seguridad de la base de datos | `CafeDatabaseSG`: solo TCP 3306 desde `CafeSecurityGroup` |

---

## 🛠️ Desarrollo

### Tarea 1: Generar pedidos en la cafetería

Antes de migrar, hice pedidos en el sitio web para tener datos con los que comparar después.

> Omití la captura del panel de credenciales del laboratorio porque mostraba las claves de acceso.

![Consola de AWS](img/c1.png)

![Sitio de la cafetería](img/c3.png)

![Menú con el pedido](img/c4.png)

![Confirmación del pedido #1: $14.50](img/c5.png)

### Tarea 2: Crear la instancia de RDS con la AWS CLI

**2.1 y 2.2 Conectarse a CLI Host y configurar la CLI**

![Buscar EC2](img/c6.png)

![Instancia CLI Host](img/c7.png)

![EC2 Instance Connect](img/c8.png)

![Terminal](img/c9.png)

![aws configure (claves ocultas)](img/c10.png)

**2.3 Grupo de seguridad `CafeDatabaseSG`**

Creé el grupo y le agregué una regla de entrada que permite **MySQL (TCP 3306) solo desde las instancias que tienen `CafeSecurityGroup`**. En lugar de un rango de IP uso el *grupo de seguridad de origen*, así que solo la aplicación puede llegar a la base de datos.

```bash
aws ec2 create-security-group \
--group-name CafeDatabaseSG \
--description "Security group for Cafe database" \
--vpc-id <CafeVpcID>

aws ec2 authorize-security-group-ingress \
--group-id <CafeDatabaseSG Group ID> \
--protocol tcp --port 3306 \
--source-group <CafeSecurityGroup Group ID>

aws ec2 describe-security-groups \
--query "SecurityGroups[*].[GroupName,GroupId,IpPermissions]" \
--filters "Name=group-name,Values='CafeDatabaseSG'"
```

![create-security-group](img/c11.png)

![GroupId del grupo nuevo](img/c12.png)

![Regla de entrada 3306](img/c13.png)

![describe-security-groups](img/c14.png)

![Regla con UserIdGroupPairs = CafeSecurityGroup](img/c15.png)

**Subredes privadas y grupo de subredes**

RDS exige un **grupo de subredes con al menos dos zonas de disponibilidad**, aunque la instancia sea de una sola zona. Por eso creé dos subredes privadas: la 1 en la misma zona que `CafeInstance` (us-west-2a) y la 2 en us-west-2b. Elegí bloques CIDR dentro de 10.200.0.0/20 que no se superponen con la subred pública.

```bash
aws ec2 create-subnet --vpc-id <CafeVpcID> \
--cidr-block 10.200.2.0/23 --availability-zone us-west-2a

aws ec2 create-subnet --vpc-id <CafeVpcID> \
--cidr-block 10.200.10.0/23 --availability-zone us-west-2b

aws rds create-db-subnet-group \
--db-subnet-group-name "CafeDB Subnet Group" \
--db-subnet-group-description "DB subnet group for Cafe" \
--subnet-ids <Subnet 1 ID> <Subnet 2 ID> \
--tags "Key=Name,Value= CafeDatabaseSubnetGroup"
```

![Subred privada 1 (us-west-2a)](img/c16.png)

![Subred privada 2 (us-west-2b)](img/c17.png)

![Grupo de subredes con ambas subredes activas](img/c18.png)

**2.4 Crear la instancia MariaDB**

```bash
aws rds create-db-instance \
--db-instance-identifier CafeDBInstance \
--engine mariadb \
--engine-version 10.11.13 \
--db-instance-class db.t3.micro \
--allocated-storage 20 \
--availability-zone us-west-2a \
--db-subnet-group-name "CafeDB Subnet Group" \
--vpc-security-group-ids <CafeDatabaseSG Group ID> \
--no-publicly-accessible \
--master-username root --master-user-password '<contraseña del laboratorio>'
```

> **Nota:** la guía indica la versión `10.5.13` de MariaDB, pero usé la **`10.11.13`**, porque las versiones antiguas del motor dejan de estar disponibles en RDS con el tiempo. Se puede revisar cuáles hay con `aws rds describe-db-engine-versions --engine mariadb`.

![create-db-instance](img/c19.png)

Consulté el estado varias veces hasta que pasó de **creating** a **backing-up** y luego a **available**:

```bash
aws rds describe-db-instances \
--db-instance-identifier CafeDBInstance \
--query "DBInstances[*].[Endpoint.Address,AvailabilityZone,PreferredBackupWindow,BackupRetentionPeriod,DBInstanceStatus]"
```

![creating](img/c20.png)

![backing-up](img/c21.png)

![available, con el punto de enlace](img/c22.png)

La salida también muestra la **ventana de respaldo** (12:48–13:18 UTC) y el **periodo de retención** de 1 día, que son los valores por defecto.

### Tarea 3: Migrar los datos

Me conecté a `CafeInstance` y generé un respaldo de `cafe_db` con `mysqldump`:

```bash
mysqldump --user=root --password='<contraseña>' \
--databases cafe_db --add-drop-database > cafedb-backup.sql
```

![CafeInstance](img/c23.png)

![Conectar](img/c24.png)

![mysqldump](img/c25.png)

![Contenido de cafedb-backup.sql](img/c26.png)

> **Problema:** al restaurar copié la línea completa que había anotado, `RDS Instance Database Endpoint Address: cafedbinstance...`, dentro de `--host`. El cliente `mysql` no la reconoció como opción válida y solo mostró su ayuda (*Usage: mysql [OPTIONS]*).
>
> ![El comando muestra la ayuda de mysql](img/c27.png)
>
> **Solución:** dejé en `--host` solo la dirección del punto de enlace y la restauración funcionó.
>
> ![Restauración correcta](img/c28.png)

```bash
mysql --user=root --password='<contraseña>' \
--host=<punto de enlace de RDS> \
< cafedb-backup.sql
```

Para comprobar la migración me conecté a la base de datos en RDS y consulté la tabla `product`. El servidor ahora responde como **MariaDB 10.11.13 managed by https://aws.amazon.com/rds/** y devuelve los 9 productos:

![Sesión en RDS](img/c29.png)

![select * from product: 9 filas](img/c30.png)

![exit](img/c31.png)

### Tarea 4: Apuntar la aplicación a RDS

La aplicación lee la conexión desde **Parameter Store**, así que no tuve que tocar código. Solo cambié el valor de **`/cafe/dbUrl`**, del DNS de la EC2 al punto de enlace de RDS.

![Buscar Systems Manager](img/c32.png)

![Almacén de parámetros](img/c33.png)

![Parámetros /cafe](img/c34.png)

![/cafe/dbUrl apuntando a la EC2](img/c35.png)

![Editar el parámetro](img/c36.png)

![Nuevo valor: punto de enlace de RDS](img/c37.png)

![Parámetro actualizado](img/c38.png)

Luego abrí el **historial de pedidos**, que mostraba los mismos pedidos de antes de la migración. Hice dos pedidos nuevos (#4 y #5) y también se guardaron, así que la aplicación ya escribe en RDS.

![Historial: pedidos anteriores conservados](img/c39.png)

![Pedidos nuevos guardados en RDS](img/c40.png)

### Tarea 5: Supervisar RDS con CloudWatch

RDS envía métricas a CloudWatch **cada minuto**. Las revisé en la pestaña **Supervisión** de `cafedbinstance`.

![Aurora and RDS](img/c41.png)

![Bases de datos: cafedbinstance disponible](img/c42.png)

![Pestaña Supervisión](img/c43.png)

| Métrica | Qué mide |
|---|---|
| `CPUUtilization` | % de CPU (alta al crear la instancia y estable después) |
| `DatabaseConnections` | Conexiones abiertas |
| `FreeStorageSpace` | Almacenamiento libre (≈18 GB de 20) |
| `FreeableMemory` | RAM disponible |
| `WriteIOPS` / `ReadIOPS` | Operaciones de escritura y lectura por segundo |

![CPUUtilization](img/c44.png)

![DatabaseConnections](img/c45.png)

![FreeStorageSpace](img/c46.png)

![FreeableMemory](img/c47.png)

![Red, ReadIOPS y latencia](img/c48.png)

![WriteIOPS](img/c49.png)

**Probar `DatabaseConnections`:** abrí una sesión `mysql` desde `CafeInstance`, y al minuto el gráfico subió a **1 conexión**. Al salir con `exit`, volvió a 0.

![Sesión abierta](img/c50.png)

![Consulta](img/c51.png)

![El gráfico sube a 1 conexión](img/c52.png)

![Métrica en CloudWatch](img/c53.png)

![exit](img/c54.png)

![La conexión vuelve a 0](img/c55.png)

![Más métricas](img/c56.png)

![Panel de supervisión](img/c57.png)

---

## ✅ Resultado

Migré la base de datos de la cafetería desde una EC2 a **Amazon RDS for MariaDB** en subredes privadas, sin perder pedidos, y reconfiguré la aplicación cambiando un solo parámetro. La base de datos queda aislada: no es pública y solo acepta conexiones desde la instancia de la aplicación.

## 💡 Conceptos clave

- **Base de datos administrada:** RDS se ocupa de los parches, los respaldos automáticos, el monitoreo y, si se activa, la alta disponibilidad Multi-AZ.
- **Grupo de subredes de BD:** RDS necesita subredes en al menos dos zonas de disponibilidad.
- **Grupo de seguridad como origen:** permitir el tráfico desde un grupo de seguridad en vez de un rango de IP es más seguro y no depende de direcciones.
- **`mysqldump` + `mysql`:** sirven para exportar e importar una base de datos MySQL/MariaDB como SQL.
- **Configuración externa:** gracias a Parameter Store, cambiar de base de datos no requirió tocar la aplicación.
- **Métricas de CloudWatch:** permiten ver el uso de CPU, las conexiones, el almacenamiento y la memoria de la instancia.

## 🔗 Recursos

- [AWS CLI: aws rds create-db-instance](https://docs.aws.amazon.com/cli/latest/reference/rds/create-db-instance.html)
- [Trabajar con grupos de subredes de base de datos](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html)
- [Importar datos a MariaDB en RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/MariaDB.Procedural.Importing.html)
- [Métricas de CloudWatch para Amazon RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-metrics.html)

---

⬅️ [Lab 177 · Desafío: AWS Lambda](../../12-modulo-serverless-y-contenedores/02-lab-177-desafio-aws-lambda/) · [Índice](../../README.md) · [Lab 180 · Configuración de Amazon VPC](../../14-modulo-servicios-de-redes/01-lab-180-configuracion-de-amazon-vpc/) ➡️
