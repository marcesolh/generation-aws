# Lab 175 · Uso del escalado automático en AWS (Linux)

> **AWS re/Start · Generation Chile** — Módulo 11 · Escalado y resolución de nombres

| | |
|---|---|
| **Servicios** | Amazon EC2 (AMI, plantillas de lanzamiento), Elastic Load Balancing (Application Load Balancer), Amazon EC2 Auto Scaling, Amazon CloudWatch |
| **Herramientas** | AWS CLI (desde la instancia *Command Host*), consola de AWS |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Crear con la **AWS CLI** un servidor web y una AMI a partir de él, y luego usar esa AMI para montar desde la consola un entorno que escala solo: balanceador de carga + grupo de Auto Scaling.

**Temas tratados**

- Crear una instancia EC2 con la AWS CLI
- Crear una AMI con la AWS CLI
- Crear una plantilla de lanzamiento
- Crear un grupo de Auto Scaling con política de escalado según la carga

> A diferencia del [Lab 174](../01-lab-174-escalado-y-balanceo-de-carga/), aquí el servidor web y la AMI se crean **por línea de comandos**.

## 🏗️ Arquitectura

**Inicial:** solo la instancia *Command Host* en una subred pública.

![Arquitectura inicial](img/arquitectura-inicial.png)

**Final:** un Application Load Balancer en las subredes públicas y un grupo de Auto Scaling con instancias *WebApp* en las subredes privadas de dos zonas.

![Arquitectura final](img/arquitectura-final.png)

---

## 🛠️ Desarrollo

### Tarea 1: Crear la AMI con la AWS CLI

**1.1 Conectarse a Command Host**

Desde **EC2 → Instancias** seleccioné **Command Host** y me conecté con **EC2 Instance Connect**.

![Buscar EC2](img/c1.png)

![Command Host](img/c2.png)

![EC2 Instance Connect](img/c3.png)

![Terminal](img/c4.png)

**1.2 Configurar la AWS CLI**

Comprobé la región de la instancia consultando sus metadatos y configuré la CLI:

```bash
curl http://169.254.169.254/latest/dynamic/instance-identity/document | grep region
aws configure
cd /home/ec2-user/
```

![Región us-west-2](img/c5.png)

![aws configure (claves ocultas)](img/c7.png)

![Cambiar de directorio](img/c8.png)

**1.3 Crear el servidor web**

Revisé el script de datos de usuario. Instala Apache, PHP y la herramienta `stress`, descarga una pequeña app para generar carga y, al final, **borra historiales y llaves autorizadas** para que no queden en la AMI.

```bash
more UserData.txt
```

![UserData.txt](img/c9.png)

Lancé la instancia con los valores del panel *Details* del laboratorio (`KEYNAME`, `AMIID`, `HTTPACCESS`, `SUBNETID`):

```bash
aws ec2 run-instances --key-name vockey --instance-type t3.micro --image-id <AMIID> \
  --user-data file:///home/ec2-user/UserData.txt --security-group-ids <HTTPACCESS> \
  --subnet-id <SUBNETID> --associate-public-ip-address \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=WebServer}]' \
  --output text --query 'Instances[*].InstanceId'
```

> **Problema encontrado:** el primer intento falló con **`AuthFailure`**: AWS no pudo validar las credenciales.
>
> ![AuthFailure](img/c10.png)
>
> **Solución:** abrí el archivo de credenciales con `vi ~/.aws/credentials` y pegué el bloque `[default]` que entrega el panel *AWS Details* del laboratorio, que incluye el **token de sesión**. Las credenciales temporales no funcionan sin ese token. *(No incluyo esas capturas porque muestran las claves completas.)*
>
> ![Editar credenciales](img/c11.png)

Con las credenciales corregidas, el comando devolvió el ID de la nueva instancia:

![Instancia creada](img/c14.png)

Esperé a que estuviera en ejecución y obtuve su DNS público:

```bash
aws ec2 wait instance-running --instance-ids <NEW-INSTANCE-ID>
aws ec2 describe-instances --instance-id <NEW-INSTANCE-ID> --query 'Reservations[0].Instances[0].NetworkInterfaces[0].Association.PublicDnsName'
```

![wait instance-running](img/c15.png)

![DNS público](img/c16.png)

Al abrir el DNS en el navegador apareció la app **Generate Load** (sin presionar *Start Stress* todavía).

![App Generate Load](img/c17.png)

**1.4 Crear la AMI**

```bash
aws ec2 create-image --name WebServerAMI --instance-id <NEW-INSTANCE-ID>
```

El comando devolvió el ID de la imagen, `ami-0fc86e041b3d2df40`.

![create-image](img/c18.png)

> `create-image` **reinicia la instancia** por defecto, para que el sistema de archivos quede consistente en la imagen.

### Tarea 2: Crear el entorno de Auto Scaling

**2.1 Application Load Balancer**

| Opción | Valor |
|---|---|
| Nombre | `WebServerELB` |
| VPC | `Lab VPC` |
| Subredes | *Public Subnet 1* y *Public Subnet 2* |
| Grupo de seguridad | `HTTPAccess` (quitando el predeterminado) |
| Grupo de destino | `webserver-app` (instancias, HTTP:80), comprobación de estado en **`/index.php`** |

![Balanceadores de carga](img/c19.png)

![Tipos](img/c20.png)

![Application Load Balancer](img/c21.png)

![Nombre WebServerELB](img/c22.png)

![Mapeo de red](img/c23.png)

![Grupo de seguridad predeterminado](img/c24.png)

![Elegir HTTPAccess](img/c25.png)

![HTTPAccess seleccionado](img/c26.png)

![Agentes de escucha](img/c27.png)

![Crear grupo de destino](img/c28.png)

![webserver-app](img/c29.png)

![Ruta /index.php](img/c30.png)

![Atributos](img/c31.png)

![Registrar destinos (ninguno)](img/c32.png)

![Revisar](img/c33.png)

![Crear grupo de destino](img/c34.png)

![Grupo de destino creado](img/c35.png)

![Elegir webserver-app](img/c36.png)

![Reenviar a webserver-app](img/c37.png)

![Crear balanceador](img/c38.png)

![WebServerELB creado](img/c39.png)

![Balanceador en aprovisionamiento](img/c40.png)

![Nombre DNS](img/c41.png)

**2.2 Plantilla de lanzamiento**

| Opción | Valor |
|---|---|
| Nombre | `web-app-launch-template` |
| Descripción | `A web server for the load test app` |
| AMI | **Mis AMI → `WebServerAMI`** |
| Tipo de instancia | `t3.micro` |
| Par de claves | No incluir |
| Grupo de seguridad | `HTTPAccess` |

![Plantillas de lanzamiento](img/c42.png)

![Crear plantilla](img/c43.png)

![WebServerAMI](img/c44.png)

![t3.micro](img/c45.png)

![Sin par de claves](img/c46.png)

![HTTPAccess](img/c47.png)

![Crear plantilla](img/c48.png)

![Plantilla creada](img/c49.png)

![Lista de plantillas](img/c50.png)

**2.3 Grupo de Auto Scaling**

| Paso | Configuración |
|---|---|
| Nombre | `Web App Auto Scaling Group` |
| Red | `Lab VPC`, *Private Subnet 1* (10.0.2.0/24) y *Private Subnet 2* (10.0.4.0/24) |
| Balanceo de carga | Grupo de destino existente `webserver-app` |
| Comprobaciones de estado | Activar las de Elastic Load Balancing |
| Tamaño | Deseada **2**, mínima **2**, máxima **4** |
| Política | Seguimiento de destino: **CPU promedio al 50 %** |
| Etiqueta | `Name` = `WebAppMarce` |

![Plantilla seleccionada](img/c51.png)

![Crear grupo de Auto Scaling](img/c52.png)

![Nombre del grupo](img/c53.png)

![Siguiente](img/c54.png)

![Subredes privadas](img/c55.png)

![Integrar con otros servicios](img/c56.png)

![Grupo de destino webserver-app](img/c57.png)

![Comprobaciones de estado de ELB](img/c58.png)

![Tamaño por defecto](img/c59.png)

![Tamaño 2 / 2 / 4](img/c60.png)

![Política de seguimiento de destino al 50 %](img/c61.png)

![Configuración adicional](img/c62.png)

![Notificaciones](img/c63.png)

![Etiqueta WebAppMarce](img/c64.png)

![Revisar 1](img/c65.png)

![Revisar 2](img/c66.png)

![Revisar 3](img/c67.png)

![Crear grupo](img/c68.png)

![Grupo creado con su política](img/c69.png)

### Tarea 3: Verificar Auto Scaling

1. Auto Scaling lanzó **dos instancias WebAppMarce**, una en cada zona, que pasaron las comprobaciones de estado.

   ![Antes: solo Command Host](img/c70.png)

   ![Nuevas instancias](img/c71.png)

   ![Detalles de las instancias](img/c72.png)

   ![Detalles de las instancias](img/c73.png)

   ![Comprobaciones superadas](img/c74.png)

2. En el grupo de destino `webserver-app` las dos instancias quedaron **Healthy**.

   ![Grupos de destino](img/c75.png)

   ![2 destinos en buen estado](img/c76.png)

### Tarea 4: Probar la carga

1. Abrí el DNS del balanceador y presioné **Start Stress**.

   ![Start Stress](img/c77.png)

2. Revisé el grupo de Auto Scaling, su **Actividad** y las alarmas de CloudWatch.

   ![Grupo de Auto Scaling](img/c78.png)

   ![Pestaña Actividad](img/c79.png)

   ![Historial de actividad](img/c80.png)

   ![Instancias](img/c81.png)

   ![Buscar CloudWatch](img/c82.png)

   ![Alarmas](img/c83.png)

   ![AlarmHigh](img/c84.png)

   ![Instancias al final](img/c85.png)

> **Observación:** en mis capturas, el historial de actividad solo muestra el lanzamiento de las **2 instancias iniciales**, y la alarma **AlarmHigh** sigue en **Correcto**, con la CPU por debajo del 50 %. No alcancé a registrar el escalado a una tercera instancia. Probablemente la carga no se sostuvo los 3 minutos que necesita la alarma, o no esperé lo suficiente. El escalado por CPU sí quedó demostrado en el [Lab 174](../01-lab-174-escalado-y-balanceo-de-carga/).

---

## ✅ Resultado

Creé por AWS CLI un servidor web y una AMI personalizada (`WebServerAMI`), y con ella monté un Application Load Balancer y un grupo de Auto Scaling de 2 a 4 instancias en subredes privadas, con una política de seguimiento de destino al 50 % de CPU. Además resolví un error de autenticación de la CLI configurando las credenciales temporales completas.

## 💡 Conceptos clave

- **Credenciales temporales:** las claves de sesión de AWS necesitan el `aws_session_token`; sin él aparece `AuthFailure`.
- **`aws ec2 wait`:** detiene el script hasta que un recurso alcanza el estado esperado (por ejemplo, `instance-running`).
- **AMI limpia:** antes de crear una imagen conviene borrar historiales y llaves para no copiar información sensible a cada instancia nueva.
- **Comprobación de estado en `/index.php`:** el balanceador verifica que la aplicación responde, no solo que la instancia está encendida.
- **Seguimiento de destino:** Auto Scaling necesita que la métrica supere el umbral de forma sostenida antes de lanzar instancias.

## 🔗 Recursos

- [Introducción a Amazon EC2 Auto Scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html)
- [Introducción a Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html)
- [AWS CLI · `create-image`](https://docs.aws.amazon.com/cli/latest/reference/ec2/create-image.html)
- [Credenciales temporales en la AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)

---

⬅️ [Lab 174 · Escalado y balanceo de carga](../01-lab-174-escalado-y-balanceo-de-carga/) · [Índice](../../README.md) · [Lab 176 · Route 53: conmutación por error](../03-lab-176-route-53-enrutamiento-por-conmutacion-por-error/) ➡️
