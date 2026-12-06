# Lab 178 · Trabajo con AWS Lambda

> **AWS re/Start · Generation Chile** — Módulo 12 · Serverless y contenedores

| | |
|---|---|
| **Servicios** | AWS Lambda (funciones y capas), Amazon EventBridge, Amazon SNS, AWS Systems Manager (Parameter Store), AWS IAM, Amazon EC2, Amazon CloudWatch Logs |
| **Lenguaje** | Python 3.10 (con la biblioteca PyMySQL) |
| **Herramientas** | Consola de AWS, AWS CLI |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Montar una solución **sin servidores** que, de lunes a sábado, consulta la base de datos de la cafetería, arma un **informe de ventas** y lo envía por **correo**.

**Temas tratados**

- Revisar los permisos de IAM que necesita cada función Lambda
- Crear una **capa de Lambda** con una biblioteca externa
- Crear funciones que extraen datos de una base de datos y envían informes
- Programar una función con EventBridge para que invoque a otra
- Usar CloudWatch Logs para diagnosticar errores

## 🏗️ Arquitectura

1. Una regla de **EventBridge** invoca `salesAnalysisReport` de lunes a sábado.
2. `salesAnalysisReport` invoca a `salesAnalysisReportDataExtractor`.
3. El extractor consulta la base de datos `cafe_db` (MariaDB en una instancia EC2 LAMP).
4. Los datos vuelven a `salesAnalysisReport`.
5. `salesAnalysisReport` da formato al informe y lo publica en el tema de SNS `salesAnalysisReportTopic`.
6. SNS lo envía por correo electrónico.

![Diagrama de arquitectura](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Revisar los roles de IAM

Cada función tiene su propio rol, con solo los permisos que necesita (**privilegio mínimo**):

| Rol | Políticas | Para qué |
|---|---|---|
| `salesAnalysisReportRole` | `AmazonSNSFullAccess`, `AmazonSSMReadOnlyAccess`, `AWSLambdaBasicRunRole`, `AWSLambdaRole` | Publicar en SNS, leer parámetros, escribir logs e **invocar otra Lambda** |
| `salesAnalysisReportDERole` | `AWSLambdaBasicRunRole`, `AWSLambdaVPCAccessRunRole` | Escribir logs y **conectarse a una VPC** |

Los dos roles confían en `lambda.amazonaws.com`, es decir, el servicio Lambda puede asumirlos.

![Consola](img/c2.png)

![IAM](img/c3.png)

![Roles "sales"](img/c4.png)

![Políticas de salesAnalysisReportRole](img/c6.png)

![AmazonSNSFullAccess](img/c7.png)

![AmazonSSMReadOnlyAccess](img/c8.png)

![AWSLambdaBasicRunRole](img/c9.png)

![AWSLambdaRole: lambda:InvokeFunction](img/c10.png)

![Lista de roles](img/c11.png)

### Tarea 2: Crear la capa y la función extractora

**2.1 Capa de Lambda `pymysqlLibrary`**

Una **capa** empaqueta código o bibliotecas para reutilizarlas en varias funciones. Subí `pymysql-v3.zip` con:

| Opción | Valor |
|---|---|
| Nombre | `pymysqlLibrary` |
| Descripción | `PyMySQL library modules` |
| Tiempo de ejecución compatible | Python 3.10 |

![Buscar Lambda](img/c12.png)

![Lambda](img/c13.png)

![Capas](img/c14.png)

![Crear capa](img/c15.png)

![Configuración de la capa](img/c16.png)

![Crear](img/c17.png)

![Capa creada (versión 1)](img/c18.png)

**2.2 Función `salesAnalysisReportDataExtractor`**

Creada desde cero, con Python 3.10 y el rol existente `salesAnalysisReportDERole`.

![Funciones](img/c19.png)

![Crear desde cero](img/c20.png)

![Roles disponibles](img/c21.png)

![salesAnalysisReportDERole](img/c22.png)

![Crear función](img/c23.png)

![Primeros pasos](img/c24.png)

![Función creada](img/c25.png)

![Código por defecto](img/c26.png)

![Lista de funciones](img/c27.png)

![Detalle de la función](img/c28.png)

**2.3 Agregar la capa a la función**

![Capas (0)](img/c29.png)

![Editar](img/c30.png)

![Editar capas](img/c31.png)

![Elegir pymysqlLibrary v1](img/c32.png)

![Capa agregada](img/c33.png)

![Capas (1)](img/c34.png)

**2.4 Importar el código**

Cambié el **controlador** a `salesAnalysisReportDataExtractor.lambda_handler` y subí el archivo `salesAnalysisReportDataExtractor-v3.zip`. La función espera recibir los datos de conexión (`dbUrl`, `dbName`, `dbUser`, `dbPassword`) en el evento.

![Funciones](img/c35.png)

![Configuración de la versión ejecutable](img/c36.png)

![Controlador por defecto](img/c37.png)

![Nuevo controlador](img/c38.png)

![Guardado](img/c39.png)

![Código fuente](img/c40.png)

![Actualizar desde .zip](img/c41.png)

![Subir archivo](img/c42.png)

![Elegir el .zip](img/c43.png)

![Código importado](img/c44.png)

![Consulta SQL del informe](img/c45.png)

**2.5 Configurar la red**

Como la base de datos está en una EC2 dentro de la VPC, la función también debe estar ahí:

| Opción | Valor |
|---|---|
| VPC | `Cafe VPC` |
| Subred | `Cafe Public Subnet 1` |
| Grupo de seguridad | `CafeSecurityGroup` |

![Configuración](img/c46.png)

![Configuración general](img/c48.png)

![Sin VPC](img/c49.png)

![Cafe VPC](img/c50.png)

![CafeSecurityGroup](img/c51.png)

![Cafe Public Subnet 1](img/c51b.png)

![VPC configurada](img/c52.png)

![Reglas del grupo de seguridad: 80 y 22](img/c53.png)

---

### Tarea 3: Probar la función extractora

**3.1 Primer intento: valores de ejemplo**

Busqué los parámetros de conexión en **Systems Manager → Parameter Store** (`/cafe/dbUrl`, `/cafe/dbName`, `/cafe/dbUser`, `/cafe/dbPassword`) y creé el evento de prueba `SARDETestEvent`.

![Servicios](img/c54.png)

![Systems Manager](img/c55.png)

![Parameter Store](img/c56.png)

![Parámetros /cafe](img/c57.png)

![Probar](img/c58.png)

![Pestaña Probar](img/c59.png)

![SARDETestEvent](img/c60.png)

![Evento con los nombres de los parámetros](img/c61.png)

![Probar](img/c62.png)

![Evento guardado](img/c63.png)

> **Problema 1:** en el evento puse los **nombres** de los parámetros (`/cafe/dbUrl`, …) en vez de sus **valores**. La función falló y el log de CloudWatch mostró *Failed to connect to the Cafe database*, porque intentó conectarse a un host llamado `/cafe/dbUrl`.
>
> ![Error](img/c64.png)
>
> ![Log: no se pudo conectar](img/c65.png)
>
> ![Revisión del código](img/c66.png)
>
> ![Configuración](img/c67.png)
>
> ![Funciones](img/c68.png)
>
> ![Configuración general](img/c69.png)
>
> ![Tiempo de espera: 3 s](img/c70.png)
>
> ![VPC](img/c71.png)
>
> ![Editar VPC](img/c72.png)
>
> **Solución:** abrí cada parámetro en Parameter Store, copié su **valor** y actualicé el evento.
>
> ![Systems Manager](img/c74.png)
>
> ![Session Manager / Systems Manager](img/c75.png)
>
> ![Valor de /cafe/dbPassword](img/c76.png)
>
> ![Funciones](img/c77.png)
>
> ![Acciones → Probar](img/c78.png)
>
> ![Error anterior](img/c79.png)
>
> ![Evento con los valores reales](img/c80.png)
>
> ![Editar evento guardado](img/c81.png)
>
> ![Probar](img/c82.png)

**3.2 Problema 2: tiempo de espera agotado**

Con los datos correctos, la función falló con **`Task timed out after 3.00 seconds`**.

![Timeout de 3 segundos](img/c83.png)

**Causa:** MySQL escucha en el puerto **3306**, y el grupo de seguridad `CafeSecurityGroup` solo permitía los puertos 22 y 80. La función esperaba la conexión hasta agotar su tiempo.

**Solución:** agregué una regla de entrada **MYSQL/Aurora (TCP 3306)** al grupo de seguridad.

![Editar VPC](img/c84.png)

![Reglas: solo 80 y 22](img/c84b.png)

![Enlace al grupo de seguridad](img/c85.png)

![Reglas de entrada](img/c86.png)

![Editar reglas](img/c87.png)

![Agregar MYSQL/Aurora 3306](img/c88.png)

![3 reglas](img/c89.png)

Con eso, la prueba fue **correcta**: `statusCode 200` y `body: []`, vacío porque todavía no había pedidos.

![Probar](img/c90.png)

![Evento](img/c91.png)

![Ejecución correcta, body vacío](img/c92.png)

**3.3 Hacer pedidos y volver a probar**

Hice un pedido en el sitio de la cafetería y repetí la prueba. Esta vez el cuerpo trajo los productos con sus cantidades.

![Sitio de la cafetería](img/c94.png)

![Menú](img/c95.png)

![Confirmación del pedido](img/c96.png)

![Funciones](img/c97.png)

![Probar](img/c98.png)

![Evento guardado](img/c99.png)

![Ejecución correcta](img/c100.png)

![Respuesta con datos](img/c101.png)

![JSON con los productos pedidos](img/c102.png)

---

### Tarea 4: Configurar las notificaciones (SNS)

Creé el tema estándar **`salesAnalysisReportTopic`** (nombre visible `SARTopic`) y una suscripción por **correo electrónico**, que confirmé desde el mensaje de AWS.

![Integración de aplicaciones](img/c103.png)

![Amazon SNS](img/c104.png)

![Temas](img/c105.png)

![Crear tema](img/c106.png)

![Crear un tema](img/c107.png)

![Tema creado](img/c108.png)

![Crear suscripción (correo oculto)](img/c109.png)

![Suscripción pendiente](img/c110.png)

![Correo de confirmación](img/c111.png)

![Suscripción confirmada](img/c112.png)

### Tarea 5: Crear la función `salesAnalysisReport`

**5.1 y 5.2 Conectarse a CLI Host y configurar la CLI**

![EC2](img/c113.png)

![CLI Host](img/c114.png)

![EC2 Instance Connect](img/c115.png)

![Terminal](img/c116.png)

![aws configure (claves ocultas)](img/c118.png)

**5.3 Crear la función con la AWS CLI**

```bash
cd activity-files
ls
aws lambda create-function \
--function-name salesAnalysisReport \
--runtime python3.9 \
--zip-file fileb://salesAnalysisReport-v2.zip \
--handler salesAnalysisReport.lambda_handler \
--region us-west-2 \
--role <ARN de salesAnalysisReportRole>
```

![activity-files](img/c119.png)

![create-function](img/c120.png)

![Dos funciones](img/c121.png)

![salesAnalysisReport](img/c122.png)

![Código](img/c123.png)

**5.4 Variable de entorno**

El código lee el ARN del tema desde una variable de entorno, así que agregué `topicARN` con el ARN de `salesAnalysisReportTopic`.

![Variables de entorno (0)](img/c124.png)

![Editar](img/c125.png)

![topicARN](img/c125b.png)

![Variable guardada](img/c126.png)

**5.5 Probar**

Con el evento `SARTestEvent` la primera ejecución también superó los **3 segundos** de tiempo de espera, porque esta función invoca a la otra y espera su respuesta. **Subí el tiempo de espera a 1 minuto** en *Configuración general*, y la prueba devolvió `"Sale Analysis Report sent."`.

![SARTestEvent](img/c127.png)

![Evento guardado](img/c128.png)

![Timeout de 3 s](img/c129.png)

![Configuración general](img/c130.png)

![Editar tiempo de espera](img/c131.png)

![Tiempo de espera: 1 minuto](img/c131b.png)

![Informe enviado](img/c132.png)

Llegó el correo **Daily Sales Analysis Report** con los productos agrupados (*Pastries* y *Drinks*):

![Correo con el informe](img/c133.png)

![Nueva prueba correcta](img/c134.png)

![Función actualizada](img/c135.png)

**5.6 Programar con EventBridge**

Agregué un desencadenador **EventBridge (CloudWatch Events)** con una regla nueva:

| Opción | Valor |
|---|---|
| Nombre | `salesAnalysisReportDailyTrigger` |
| Descripción | `Initiates report generation on a daily basis` |
| Expresión | `cron(50 15 ? * MON-SAT *)` (prueba: 15:50 UTC = 12:50 en Chile) |

![Agregar desencadenador](img/c136.png)

![Expresión cron](img/c137.png)

![Desencadenador agregado](img/c138.png)

> **Pregunta de desafío:** en producción, a las 20:00 UTC de lunes a sábado, la expresión sería **`cron(0 20 ? * MON-SAT *)`**.

---

## ✅ Resultado

Construí un flujo sin servidores en el que EventBridge dispara una Lambda, esta invoca a otra que lee la base de datos de la cafetería, y el informe llega por correo a través de SNS. En el camino resolví tres problemas reales: valores de conexión mal ingresados, un puerto 3306 cerrado y un tiempo de espera demasiado corto.

## 💡 Conceptos clave

- **Capas de Lambda:** separan las dependencias (aquí, PyMySQL) del código de la función y permiten reutilizarlas.
- **Lambda en una VPC:** para llegar a recursos privados, la función necesita subred y grupo de seguridad; y el recurso de destino debe permitir su puerto (3306 para MySQL).
- **Tiempo de espera:** el valor por defecto es 3 segundos; una función que se conecta a una base de datos o invoca a otra suele necesitar más.
- **Parameter Store:** guarda configuración (como credenciales de base de datos) fuera del código.
- **CloudWatch Logs:** el primer lugar donde mirar cuando una Lambda falla.
- **EventBridge con cron:** las expresiones usan 6 campos y siempre están en **UTC**.

## 🔗 Recursos

- [Usar AWS Lambda con eventos programados](https://docs.aws.amazon.com/lambda/latest/dg/services-cloudwatchevents.html)
- [Capas de Lambda](https://docs.aws.amazon.com/lambda/latest/dg/chapter-layers.html)
- [Conectar funciones Lambda a una VPC](https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html)
- [Acceder a los registros de CloudWatch para Lambda](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs.html)

---

[Índice](../../README.md) · [Lab 177 · Desafío: AWS Lambda](../02-lab-177-desafio-aws-lambda/) ➡️
