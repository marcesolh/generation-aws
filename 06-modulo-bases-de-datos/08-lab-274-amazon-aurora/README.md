# Lab 274 · Introducción a Amazon Aurora

> **AWS re/Start · Generation Chile** — Módulo 06 · Bases de datos

| | |
|---|---|
| **Servicios** | Amazon Aurora (MySQL), Amazon RDS, Amazon EC2, AWS Systems Manager (Session Manager) |
| **Tipo de base de datos** | Relacional (compatible con MySQL) |
| **Herramientas** | Consola de AWS, cliente MariaDB/MySQL |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Crear un clúster de Amazon Aurora, conectarse a él desde una instancia EC2 de la misma VPC y ejecutar consultas SQL sobre una tabla nueva.

**Temas tratados**

- Crear una instancia de Aurora
- Conectarse a una instancia de Amazon EC2
- Configurar la instancia EC2 para conectarse a Aurora
- Consultar la instancia de Aurora

## 📚 Tecnologías

- **Amazon Aurora:** motor de base de datos relacional administrado y compatible con MySQL y PostgreSQL. Ofrece el rendimiento de una base de datos comercial con el costo de una de código abierto.
- **Amazon RDS:** servicio que facilita crear, operar y escalar bases de datos relacionales en la nube. Aurora se administra desde la consola de RDS.
- **Amazon EC2:** servidores virtuales en la nube. En este laboratorio, la instancia **Command Host** actúa como cliente de la base de datos.

---

## 🛠️ Desarrollo

### Tarea 1: Crear una instancia de Aurora

1. En la consola, busqué **RDS** y abrí **Aurora and RDS**.

   ![Buscar RDS](img/cap1.png)

   ![Panel de Aurora and RDS](img/cap2.png)

2. En **Bases de datos** elegí **Crear base de datos → Configuración completa**.

   ![Bases de datos (vacío)](img/cap3.png)

   ![Crear base de datos → Configuración completa](img/cap4.png)

3. Configuré las opciones principales:

   | Opción | Valor |
   |---|---|
   | Método de creación | Configuración completa (estándar) |
   | Motor | Aurora (MySQL Compatible) |
   | Plantilla | Desarrollo y pruebas |
   | Identificador del clúster | `aurora` |
   | Usuario maestro | `admin` |
   | Contraseña maestra | `admin123` *(contraseña del entorno de laboratorio)* |
   | Clase de instancia | Clases ampliables → `db.t3.medium` |
   | Multi-AZ | No crear una réplica de Aurora |

   ![Motor Aurora MySQL](img/cap5.png)

   ![Plantilla Desarrollo y pruebas](img/cap6.png)

   ![Identificador y usuario](img/cap7.png)

   ![Contraseña](img/cap8.png)

   ![Clase de instancia](img/cap9.png)

   ![Sin réplica de Aurora](img/cap10.png)

   > **¿Por qué sin Multi-AZ?** Multi-AZ crea una réplica en otra zona de disponibilidad para tener alta disponibilidad. Es lo recomendado en producción, pero en un laboratorio no hace falta.

4. En **Conectividad**:

   | Opción | Valor |
   |---|---|
   | VPC | `LabVPC` |
   | Grupo de subredes | `dbsubnetgroup` |
   | Acceso público | No |
   | Grupo de seguridad | Elegir existente → `DBSecurityGroup` (quitando el predeterminado) |

   ![Conectividad](img/cap11.png)

   ![Grupo de seguridad](img/cap12.png)

   > Un **grupo de subredes** es el conjunto de subredes (normalmente privadas) donde RDS puede ubicar la base de datos. En este laboratorio lo creó AWS CloudFormation al iniciar el entorno.

5. En **Configuración adicional** puse `world` como nombre de la base de datos inicial.

6. Desactivé las opciones que no se necesitan en el laboratorio: supervisión mejorada y actualización automática de versiones secundarias. La sección **Cifrado** quedó con la clave de KMS administrada por AWS.

   ![Supervisión](img/cap13.png)

   ![Ajustes de monitorización adicional](img/cap14.png)

   ![Cifrado](img/cap15.png)

   ![Mantenimiento](img/cap16.png)

7. Elegí **Crear base de datos**. El clúster `aurora` y su instancia `aurora-instance-1` empezaron a crearse (tarda unos minutos).

   ![Crear base de datos](img/cap17.png)

   ![Base de datos creada](img/cap18.png)

### Tarea 2: Conectarse a la instancia EC2 (Command Host)

1. Fui a **EC2 → Instancias**, seleccioné **Command Host** y elegí **Conectar**.

   ![Buscar EC2](img/cap19.png)

   ![Instancias](img/cap20.png)

   ![Command Host seleccionada](img/cap21.png)

2. Elegí **Administrador de sesiones** (Session Manager) y **Conectar**. Así se abre una terminal en el navegador, sin llaves SSH.

   ![Session Manager](img/cap22.png)

   ![Conectar](img/cap23.png)

### Tarea 3: Configurar EC2 para conectarse a Aurora

1. Instalé el cliente MariaDB, que sirve para conectarse a Aurora MySQL:

   ```bash
   sudo yum install mariadb -y
   ```

   ![Instalar MariaDB](img/cap24.png)

   ![Instalación completa](img/cap25.png)

2. En **RDS → Bases de datos → aurora → Conectividad y seguridad** esperé a que la instancia estuviera **Disponible** y copié el punto de enlace de tipo **Escritor**.

   ![Puntos de enlace](img/cap26.png)

   > **Tipos de punto de enlace en Aurora**
   > - **Clúster (escritor):** apunta a la instancia principal. Es el único que acepta escrituras (INSERT, UPDATE, DELETE, DDL).
   > - **Lector (`cluster-ro`):** reparte las conexiones de solo lectura entre las réplicas. Si no hay réplicas, apunta a la principal.

3. Me conecté a Aurora desde la terminal, reemplazando `<endpoint>` por el punto de enlace copiado:

   ```bash
   mysql -u admin --password='admin123' -h <endpoint>
   ```

   ![Comando de conexión](img/cap27.png)

   ![Conectada a Aurora](img/cap28.png)

### Tarea 4: Crear una tabla, insertar registros y consultarlos

1. Listé las bases de datos y entré a `world`:

   ```sql
   SHOW DATABASES;
   USE world;
   ```

   ![SHOW DATABASES](img/cap29.png)

   ![Resultado](img/cap30.png)

   ![USE world](img/cap31.png)

2. Creé la tabla `country`:

   ```sql
   CREATE TABLE `country` (
     `Code` CHAR(3) NOT NULL DEFAULT '',
     `Name` CHAR(52) NOT NULL DEFAULT '',
     `Continent` enum('Asia','Europe','North America','Africa','Oceania','Antarctica','South America') NOT NULL DEFAULT 'Asia',
     `Region` CHAR(26) NOT NULL DEFAULT '',
     `SurfaceArea` FLOAT(10,2) NOT NULL DEFAULT '0.00',
     `IndepYear` SMALLINT(6) DEFAULT NULL,
     `Population` INT(11) NOT NULL DEFAULT '0',
     `LifeExpectancy` FLOAT(3,1) DEFAULT NULL,
     `GNP` FLOAT(10,2) DEFAULT NULL,
     `GNPOld` FLOAT(10,2) DEFAULT NULL,
     `LocalName` CHAR(45) NOT NULL DEFAULT '',
     `GovernmentForm` CHAR(45) NOT NULL DEFAULT '',
     `Capital` INT(11) DEFAULT NULL,
     `Code2` CHAR(2) NOT NULL DEFAULT '',
     PRIMARY KEY (`Code`)
   );
   ```

   ![CREATE TABLE](img/cap32.png)

3. Inserté cinco países:

   ```sql
   INSERT INTO `country` VALUES ('GAB','Gabon','Africa','Central Africa',267668.00,1960,1226000,50.1,5493.00,5279.00,'Le Gabon','Republic',902,'GA');
   INSERT INTO `country` VALUES ('IRL','Ireland','Europe','British Islands',70273.00,1921,3775100,76.8,75921.00,73132.00,'Ireland/Éire','Republic',1447,'IE');
   INSERT INTO `country` VALUES ('THA','Thailand','Asia','Southeast Asia',513115.00,1350,61399000,68.6,116416.00,153907.00,'Prathet Thai','Constitutional Monarchy',3320,'TH');
   INSERT INTO `country` VALUES ('CRI','Costa Rica','North America','Central America',51100.00,1821,4023000,75.8,10226.00,9757.00,'Costa Rica','Republic',584,'CR');
   INSERT INTO `country` VALUES ('AUS','Australia','Oceania','Australia and New Zealand',7741220.00,1901,18886000,79.8,351182.00,392911.00,'Australia','Constitutional Monarchy, Federation',135,'AU');
   ```

   ![INSERT](img/cap34.png)

4. Consulté los países con PNB mayor a 35.000 y más de 10 millones de habitantes:

   ```sql
   SELECT * FROM country WHERE GNP > 35000 AND Population > 10000000;
   ```

   La consulta devolvió **2 registros**: Australia y Tailandia.

   ![Resultado del SELECT](img/cap35.png)

---

## ✅ Resultado

Creé un clúster de Aurora MySQL en una subred privada, me conecté a él desde una instancia EC2 con Session Manager y ejecuté sentencias DDL y consultas SQL.

## 💡 Conceptos clave

- **Aurora se gestiona desde RDS**, pero separa almacenamiento y cómputo en un **clúster** con una instancia escritora y réplicas lectoras opcionales.
- **Acceso privado:** la base de datos no tiene IP pública; solo se llega a ella desde recursos de la misma VPC autorizados por el grupo de seguridad (`DBSecurityGroup`).
- **Punto de enlace escritor vs. lector:** las escrituras siempre van al escritor; las lecturas pueden repartirse con el lector.
- **Session Manager** permite abrir una terminal en EC2 sin abrir el puerto 22 ni manejar llaves SSH.

## 🔗 Recursos

- [Implementaciones Multi-AZ de Amazon RDS](https://aws.amazon.com/rds/features/multi-az/)
- [Instancias de base de datos de Amazon RDS en una VPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html)
- [¿Qué es Amazon VPC?](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [Cifrado de recursos de Amazon RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html)
- [Puntos de enlace de Amazon Aurora](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html)

---

⬅️ [Lab 273 · Organización de datos](../06-lab-273-organizacion-de-datos/) · [Índice](../../README.md) · [Lab 275 · Amazon DynamoDB](../09-lab-275-amazon-dynamodb/) ➡️
