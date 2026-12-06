# Lab 174 · Escalado y balanceo de carga de la arquitectura

> **AWS re/Start · Generation Chile** — Módulo 11 · Escalado y resolución de nombres

| | |
|---|---|
| **Servicios** | Amazon EC2 (AMI, plantillas de lanzamiento), Elastic Load Balancing (Application Load Balancer), Amazon EC2 Auto Scaling, Amazon CloudWatch |
| **Herramientas** | Consola de AWS, AWS CLI (desafío) |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Pasar de un único servidor web a una arquitectura que **reparte el tráfico** con un balanceador de carga y **agrega o quita instancias sola** según el uso de CPU.

**Temas tratados**

- Crear una AMI a partir de una instancia EC2
- Crear un Application Load Balancer y un grupo de destino
- Crear una plantilla de lanzamiento y un grupo de Auto Scaling
- Lanzar las instancias en subredes privadas de dos zonas de disponibilidad
- Usar alarmas de CloudWatch para disparar el escalado

## 🏗️ Arquitectura

**Inicial:** un solo servidor web (*Web Server 1*) en una subred pública.

![Arquitectura inicial](img/arquitectura-inicial.png)

**Final:** un Application Load Balancer en las subredes públicas reparte el tráfico entre las instancias de un grupo de Auto Scaling, que viven en subredes privadas de dos zonas de disponibilidad.

![Arquitectura final](img/arquitectura-final.png)

---

## 🛠️ Desarrollo

### Tarea 1: Crear una AMI del servidor web

Una **AMI** guarda una copia del disco de la instancia, para lanzar después otras idénticas.

En **EC2 → Instancias** seleccioné **Web Server 1** y elegí **Acciones → Imagen y plantillas → Crear imagen**:

| Campo | Valor |
|---|---|
| Nombre de la imagen | `Web Server AMI` |
| Descripción | `Lab AMI for Web Server` |

![Buscar EC2](img/c1.png)

![Acciones → Crear imagen](img/c2.png)

![Datos de la imagen](img/c3.png)

![Crear imagen](img/c4.png)

![AMI en creación](img/c5.png)

### Tarea 2: Crear el balanceador de carga

1. En **Balanceadores de carga → Crear balanceador de carga** elegí **Application Load Balancer**.

   ![Balanceadores de carga](img/c6.png)

   ![Tipos de balanceador](img/c7.png)

   ![Application Load Balancer](img/c8.png)

2. Lo configuré así:

   | Opción | Valor |
   |---|---|
   | Nombre | `LabELB` |
   | VPC | `Lab VPC` |
   | Zonas y subredes | us-west-2a → *Public Subnet 1*, us-west-2b → *Public Subnet 2* |
   | Grupo de seguridad | `Web Security Group` (quitando el predeterminado) |

   ![Mapeo de red](img/c9.png)

   ![Grupo de seguridad](img/c10.png)

   ![Agentes de escucha](img/c11.png)

3. Desde **Agentes de escucha y direccionamiento** creé el grupo de destino **`lab-target-group`** (tipo *Instancias*, HTTP:80). En el paso de registro incluí *Web Server 1* como destino.

   ![Crear grupo de destino](img/c12.png)

   ![Atributos](img/c13.png)

   ![Registrar destinos](img/c14.png)

   ![Seleccionar Web Server 1](img/c15.png)

   ![Destinos pendientes](img/c16.png)

   ![Revisar y crear](img/c17.png)

   ![Comprobación de estado](img/c18.png)

   ![Aviso de destinos pendientes](img/c19.png)

   ![Web Server 1 incluido](img/c20.png)

   ![Crear grupo de destino](img/c21.png)

   ![Grupo de destino creado](img/c22.png)

4. Volví al balanceador, seleccioné `lab-target-group` en **Reenviar a** y lo creé. Copié su **nombre DNS** para probarlo después.

   ![Elegir el grupo de destino](img/c23.png)

   ![Agente de escucha HTTP:80](img/c24.png)

   ![LabELB creado](img/c25.png)

   ![Detalles de LabELB](img/c26.png)

### Tarea 3: Crear la plantilla de lanzamiento

Una **plantilla de lanzamiento** define cómo serán las instancias que cree Auto Scaling.

| Opción | Valor |
|---|---|
| Nombre | `lab-app-launch-template` |
| Descripción | `A web server for the load test app` |
| Orientación para Auto Scaling | Activada |
| AMI | **Mis AMI → `Web Server AMI`** |
| Tipo de instancia | `t3.micro` |
| Par de claves | No incluir en la plantilla |
| Grupo de seguridad | `Web Security Group` |

![Plantillas de lanzamiento](img/c27.png)

![Crear plantilla](img/c28.png)

![Formulario](img/c29.png)

![Nombre y orientación](img/c30.png)

![Web Server AMI](img/c31.png)

![t3.micro](img/c32.png)

![Sin par de claves](img/c33.png)

![Grupo de seguridad](img/c34.png)

![Crear plantilla de lanzamiento](img/c35.png)

![Plantilla creada](img/c36.png)

![Lista de plantillas](img/c37.png)

### Tarea 4: Crear el grupo de Auto Scaling

Desde la plantilla elegí **Acciones → Crear grupo de Auto Scaling**:

| Paso | Configuración |
|---|---|
| Nombre | `Lab Auto Scaling Group` |
| Red | `Lab VPC`, *Private Subnet 1* (10.0.1.0/24) y *Private Subnet 2* (10.0.3.0/24) |
| Balanceo de carga | Asociar al grupo de destino existente `lab-target-group` |
| Comprobaciones de estado | Activar las de **Elastic Load Balancing** |
| Tamaño | Deseada **2**, mínima **2**, máxima **4** |
| Política de escalado | Seguimiento de destino: **CPU promedio al 50 %** |
| Etiqueta | `Name` = `Lab Instance` |

![Crear grupo de Auto Scaling](img/c38.png)

![Elegir plantilla](img/c39.png)

![Nombre del grupo](img/c40.png)

![Opciones de red](img/c41.png)

![Subredes privadas](img/c42.png)

![Siguiente](img/c43.png)

![Asociar al balanceador](img/c44.png)

![Comprobaciones de estado de ELB](img/c45.png)

![Siguiente](img/c46.png)

![Tamaño del grupo](img/c47.png)

![Política de seguimiento de destino al 50 %](img/c48.png)

![Siguiente](img/c49.png)

![Notificaciones](img/c50.png)

![Etiqueta Name](img/c51.png)

![Revisar](img/c52.png)

![Crear grupo](img/c53.png)

> **Problema encontrado:** el grupo se creó, pero la consola mostró un error: **la política de escalado no se pudo crear** por falta de permisos (un retraso en la propagación de permisos del rol vinculado al servicio). Más adelante la creé a mano (Tarea 6).

![Error al crear la política](img/c54.png)

### Tarea 5: Comprobar el balanceo de carga

1. Auto Scaling lanzó dos instancias **Lab Instance** nuevas, una en cada zona.

   ![Lab Instances iniciándose](img/c55.png)

2. En `lab-target-group` los destinos quedaron **en buen estado**: las dos *Lab Instance* más *Web Server 1*, que había registrado al crear el grupo.

   ![Balanceador activo](img/c56.png)

   ![3 destinos en buen estado](img/c57.png)

3. Al abrir el **nombre DNS del balanceador** en el navegador apareció la aplicación **Load Test** con su metadato de instancia y zona.

   ![Aplicación vía el balanceador](img/c58.png)

### Tarea 6: Probar Auto Scaling

1. Como la política no se había creado, fui a **Auto Scaling → Lab Auto Scaling Group → Escalado automático** y creé una **política de escalado dinámico** de seguimiento de destino: *Utilización promedio de la CPU*, valor **50**.

   ![Buscar CloudWatch](img/c59.png)

   ![CloudWatch](img/c60.png)

   ![Sin políticas de escalado](img/c61.png)

   ![Crear política dinámica](img/c62.png)

   ![Crear](img/c63.png)

   ![Política creada](img/c64.png)

2. En **CloudWatch → Alarmas** aparecieron las dos alarmas que crea la política:
   - **AlarmHigh** (CPU > 50 % durante 3 minutos) → agrega instancias.
   - **AlarmLow** (CPU < 35 % durante 15 minutos) → quita instancias.

   Sin carga, *AlarmHigh* estaba en **Correcto** y *AlarmLow* en **En modo alarma**.

   ![Alarmas](img/c65.png)

   ![Seleccionar AlarmHigh](img/c66.png)

   ![AlarmHigh en Correcto](img/c67.png)

   ![AlarmLow en alarma](img/c68.png)

3. En la aplicación elegí **Load Test**, que genera carga de CPU. El uso subió a 72 % y después a 78 %.

   ![CPU al 0 %](img/c69.png)

   ![Generando carga: 72 %](img/c70.png)

   ![AlarmHigh todavía en Correcto](img/c71.png)

   ![CPU al 78 %](img/c72.png)

4. Tras unos minutos, **AlarmHigh pasó a En modo alarma** y Auto Scaling lanzó más instancias: el grupo llegó a **4 Lab Instance** (el máximo).

   ![AlarmHigh en alarma](img/c73.png)

   ![Más instancias creadas](img/c74.png)

   ![5 instancias en total](img/c75.png)

### Tarea 7: Terminar Web Server 1

El paso final era terminar *Web Server 1*, que ya no hacía falta. Llegué hasta el menú **Terminar (eliminar) instancia**, pero la **mantuve encendida para usarla en el desafío opcional**.

![Menú Terminar instancia](img/c76.png)

---

### Desafío opcional: crear una AMI con la AWS CLI *(no completado)*

El desafío consistía en conectarse a una instancia, configurar las credenciales de la AWS CLI y crear una AMI con un comando.

1. Me conecté a *Web Server 1* con EC2 Instance Connect y configuré la CLI.

   ![Web Server 1](img/c77.png)

   ![EC2 Instance Connect](img/c78.png)

   ![aws configure (claves ocultas)](img/c79.png)

2. Los intentos fallaron:
   - `aws ec2 create-image` sin parámetros pidió el argumento obligatorio `--instance-id`.
   - `aws ec2 describe-instances` respondió **`AuthFailure`**: AWS no pudo validar las credenciales ingresadas.
   - La consulta a los metadatos de la instancia devolvió **404**.

   ![create-image sin --instance-id](img/c80.png)

   ![AuthFailure](img/c81.png)

   ![AuthFailure y 404 de metadatos](img/c82.png)

3. Intenté crear la imagen desde la consola, pero ya existía una AMI con el nombre `Web Server AMI`, así que no se pudo.

   ![Acciones → Crear imagen](img/c83.png)

   ![Formulario vacío](img/c84.png)

   ![Mismo nombre](img/c85.png)

   ![Error: nombre de AMI en uso](img/c86.png)

**Qué haría distinto:** volver a copiar las credenciales del panel *AWS Details* (expiran con la sesión del laboratorio) y ejecutar el comando completo con un nombre nuevo:

```bash
aws ec2 create-image --instance-id <ID-de-la-instancia> --name "Web Server AMI CLI" --description "AMI creada con la AWS CLI"
```

---

## ✅ Resultado

Convertí un servidor único en una arquitectura escalable y tolerante a fallos: un Application Load Balancer en dos zonas de disponibilidad y un grupo de Auto Scaling que pasó solo de 2 a 4 instancias cuando la CPU superó el 50 %.

## 💡 Conceptos clave

- **AMI personalizada:** permite lanzar copias idénticas de un servidor ya configurado.
- **Application Load Balancer:** reparte las solicitudes HTTP entre varias instancias y solo envía tráfico a las que pasan la comprobación de estado.
- **Plantilla de lanzamiento + grupo de Auto Scaling:** la plantilla define *cómo* es cada instancia; el grupo decide *cuántas* hay (mínimo, deseado, máximo).
- **Seguimiento de destino:** Auto Scaling crea alarmas de CloudWatch y ajusta la cantidad de instancias para mantener la métrica (aquí, CPU al 50 %).
- **Subredes privadas detrás del balanceador:** las instancias no quedan expuestas a internet; solo el balanceador recibe tráfico público.

## 🔗 Recursos

- [Introducción a Amazon EC2 Auto Scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html)
- [Introducción a Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html)
- [Políticas de seguimiento de destino](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html)
- [AWS CLI · `create-image`](https://docs.aws.amazon.com/cli/latest/reference/ec2/create-image.html)

---

[Índice](../../README.md) · [Lab 175 · Escalado automático](../02-lab-175-escalado-automatico/) ➡️
