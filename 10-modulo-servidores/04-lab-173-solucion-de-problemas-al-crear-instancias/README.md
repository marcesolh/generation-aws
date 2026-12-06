# Lab 173 · Solución de problemas al crear una instancia EC2

> **AWS re/Start · Generation Chile** — Módulo 10 · Servidores

| | |
|---|---|
| **Servicios** | Amazon EC2, EC2 Instance Connect, Amazon VPC (grupos de seguridad) |
| **Pila instalada** | LAMP: Linux, Apache, MariaDB, PHP |
| **Herramientas** | AWS CLI, script Bash, editor `vi` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Lanzar con la AWS CLI una instancia EC2 que aloja la aplicación web de la cafetería sobre una pila **LAMP**. El script de lanzamiento entregado **tiene errores a propósito**: el desafío es encontrarlos y corregirlos.

**Temas tratados**

- Lanzar una instancia EC2 mediante un script de la AWS CLI
- Diagnosticar y corregir errores en comandos de la AWS CLI y en la configuración de EC2

## 🏗️ Arquitectura

La instancia `cafeserver` está en una subred pública, protegida por el grupo de seguridad `cafeSG`. Ejecuta Apache, PHP y la base de datos MariaDB `cafe_db`.

![Diagrama de arquitectura](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Conectarse a la instancia CLI Host

Desde **EC2 → Instancias** seleccioné **CLI Host** y me conecté con **EC2 Instance Connect**.

![Consola de EC2](img/c1.png)

![Instancia CLI Host](img/c2.png)

### Tarea 2: Configurar la AWS CLI

```bash
aws configure
```

Ingresé la `AccessKey`, la `SecretKey`, la región `us-west-2` y el formato `json`.

![aws configure (claves ocultas)](img/c3.png)

### Tarea 3: Revisar y ejecutar el script

1. Antes de modificar nada, hice un respaldo del script:

   ```bash
   cd ~/sysops-activity-files/starters
   cp create-lamp-instance-v2.sh create-lamp-instance.backup
   ```

   ![Respaldo del script](img/c4.png)

2. Abrí el script en modo de solo lectura para entender qué hace:

   ```bash
   view create-lamp-instance-v2.sh
   ```

   ![Abrir el script](img/c5.png)

   ![Contenido del script](img/c6.png)

   En resumen, el script:
   - Define el tipo de instancia (`t3.small`).
   - Recorre las regiones de AWS hasta encontrar la VPC **Cafe VPC** y guarda su ID y su región.
   - Obtiene la subred, el par de claves y la AMI.
   - Borra la instancia `cafeserver` y el grupo de seguridad `cafeSG` si ya existen de una ejecución anterior.
   - Crea un grupo de seguridad con los puertos 22 y 80 abiertos.
   - Lanza la instancia con un script de datos de usuario y espera a que tenga IP pública.

3. Revisé el script de datos de usuario, que instala Apache, MariaDB y PHP, y descarga e instala la aplicación de la cafetería y su base de datos:

   ```bash
   cat create-lamp-instance-userdata-v2.txt
   ```

   ![Datos de usuario](img/c7.png)

4. Ejecuté el script:

   ```bash
   ./create-lamp-instance-v2.sh
   ```

   ![Ejecutar el script](img/c8.png)

---

## 🔧 Problemas encontrados y cómo los resolví

### Problema 1: la AMI "no existe"

El script falló con este error:

```
An error occurred (InvalidAMIID.NotFound) when calling the RunInstances operation:
The image id '[ami-0a548888746409a3d]' does not exist
```

![Error InvalidAMIID.NotFound](img/c9.png)

**Causa:** el script encontraba la VPC, la subred y la AMI en **`us-west-2`**, pero el comando `run-instances` tenía la región **escrita a mano con otro valor** (`us-east-1`). Los ID de AMI son distintos en cada región, así que en esa región la AMI no existía.

![Región escrita a mano en run-instances](img/c10.png)

### Problema 2: la página web no cargaba

Al revisar el script con más detalle encontré un segundo error: la regla del grupo de seguridad que debía abrir el **puerto 80** (HTTP) en realidad abría el **puerto 8080**. Con eso, la instancia se crearía, pero el navegador no podría llegar al servidor web.

![Puerto 8080 y región incorrecta](img/c13.png)

### Corrección

Edité el script con `vi` y corregí las dos líneas:

| Línea | Antes | Después |
|---|---|---|
| Regla de entrada del grupo de seguridad | `--port 8080` | `--port 80` |
| Región de `run-instances` | `--region us-east-1` | `--region us-west-2` |

![Script corregido](img/c14.png)

> Una alternativa más robusta habría sido usar la variable **`--region $region`**, que el script ya había calculado, en lugar de un valor escrito a mano.

Cada vez que volví a ejecutar el script, me pidió borrar el grupo de seguridad que había quedado de la ejecución anterior; respondí **Y**.

![Nueva ejecución](img/c11.png)

![Borrar el grupo de seguridad anterior](img/c12.png)

![Ejecución con el script corregido](img/c15.png)

Esta vez el script abrió los puertos 22 y 80, creó la instancia en `us-west-2` y mostró su IP pública.

![Instancia creada](img/c16.png)

![IP pública de la instancia LAMP](img/c17.png)

---

### Tarea 4: Verificar el sitio web

1. Abrí `http://<IP-pública>/cafe` y cargó la página de la cafetería.

   ![Sitio de la cafetería](img/c18.png)

2. En **Menu** elegí productos y envié un pedido.

   ![Menú: pastelería](img/c19.png)

   ![Menú: bebidas](img/c20.png)

3. Apareció la confirmación con el detalle del pedido. Los pedidos quedan guardados en la base de datos MariaDB de la propia instancia.

   ![Confirmación del pedido](img/c21.png)

---

## ✅ Resultado

Encontré y corregí dos errores en un script de la AWS CLI: una región escrita a mano que no coincidía con la de los recursos y un puerto equivocado en el grupo de seguridad. Con el script corregido lancé una instancia LAMP con la aplicación de la cafetería funcionando, incluidos los pedidos guardados en su base de datos.

## 💡 Conceptos clave

- **Los ID de AMI son regionales:** la misma imagen tiene un ID distinto en cada región. Un error `InvalidAMIID.NotFound` suele indicar que se está usando la región equivocada.
- **Evitar valores escritos a mano:** si el script ya calcula un valor (como `$region`), conviene reutilizarlo.
- **Un puerto mal configurado no da error al crear la instancia,** pero sí deja el servicio inaccesible. Herramientas como `nmap` ayudan a comprobar qué puertos responden.
- **Respaldar antes de editar** (`cp archivo archivo.backup`) permite volver atrás si algo sale mal.
- **Pila LAMP:** Linux + Apache + MySQL/MariaDB + PHP en una sola máquina; una forma común de alojar un sitio con base de datos.

## 🔗 Recursos

- [Lanzar, enumerar y terminar instancias de EC2 con la AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-services-ec2-instances.html)
- [Conectarse con EC2 Instance Connect](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-linux-inst-eic.html)
- [Datos de usuario y scripts de shell](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html)

---

⬅️ [Lab 172 · Ejercicio de instancia EC2](../03-lab-172-ejercicio-de-instancia-ec2/) · [Índice](../../README.md)
