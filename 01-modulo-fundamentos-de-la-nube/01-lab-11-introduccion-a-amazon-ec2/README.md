# Lab 11 · Introducción a Amazon EC2

> **AWS re/Start · Generation Chile** — Módulo 01 · Fundamentos de la nube

| | |
|---|---|
| **Servicios** | Amazon EC2, Amazon EBS, Amazon CloudWatch, Amazon VPC (grupos de seguridad) |
| **Sistema operativo** | Amazon Linux 2023 |
| **Herramientas** | Consola de administración de AWS, script de datos de usuario (Bash) |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Lanzar un servidor web en Amazon EC2 y administrarlo durante todo su ciclo de vida: supervisarlo, abrirle el tráfico HTTP, cambiarle el tamaño y, por último, terminarlo después de probar la protección de terminación.

**Temas tratados**

- Lanzar un servidor web con protección de terminación habilitada
- Supervisar la instancia EC2
- Modificar el grupo de seguridad para permitir el acceso HTTP
- Cambiar el tipo de instancia y el tamaño del volumen EBS
- Probar la protección de terminación
- Terminar la instancia

## 🏗️ Arquitectura

Una instancia EC2 que actúa como servidor web, dentro de una zona de disponibilidad y protegida por un grupo de seguridad.

![Diagrama de arquitectura](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Lanzar una instancia EC2

1. En la consola busqué **EC2** y abrí el panel del servicio. Desde ahí elegí **Lanzar instancia**.

   ![Buscar EC2](img/c1.png)

   ![Panel de EC2](img/c2.png)

   ![Lanzar instancia](img/c3.png)

2. Configuré la instancia:

   | Opción | Valor |
   |---|---|
   | Nombre | `Web Server` |
   | AMI | Amazon Linux 2023 (predeterminada) |
   | Tipo de instancia | `t3.micro` (2 vCPU, 1 GiB de memoria) |
   | Par de claves | Continuar sin un par de claves |

   ![Nombre y AMI](img/c4.png)

   ![Tipo de instancia](img/c5.png)

   ![Sin par de claves](img/c6.png)

   > No se usa par de claves porque en este laboratorio no se inicia sesión en la instancia.

3. En **Configuraciones de red** elegí **Editar** y configuré:

   | Opción | Valor |
   |---|---|
   | VPC | `Lab VPC` |
   | Grupo de seguridad | Crear uno nuevo: `Web Server security group` |
   | Descripción | `Security group for my web server` |
   | Reglas de entrada | Eliminé la regla SSH que venía por defecto |

   ![Configuración de red por defecto](img/c7.png)

   ![Editar la configuración de red](img/c8.png)

   ![Lab VPC y grupo de seguridad](img/c9.png)

   ![Regla SSH por defecto](img/c10.png)

   ![Sin reglas de entrada](img/c11.png)

   > Un **grupo de seguridad** funciona como un firewall virtual de la instancia. Al quitar SSH, la instancia queda sin ningún puerto abierto, lo que mejora su seguridad.

4. Mantuve el almacenamiento predeterminado: un volumen raíz EBS de **8 GiB** (gp3).

   ![Almacenamiento](img/c12.png)

5. En **Detalles avanzados** habilité la **Protección de terminación**.

   ![Detalles avanzados](img/c13.png)

   ![Habilitar protección de terminación](img/c14.png)

6. En **Datos de usuario** pegué un script que se ejecuta al iniciar la instancia:

   ```bash
   #!/bin/bash
   yum -y install httpd
   systemctl enable httpd
   systemctl start httpd
   echo '<html><h1>Hello From Your Web Server!</h1></html>' > /var/www/html/index.html
   ```

   El script instala el servidor web Apache (`httpd`), lo configura para que arranque solo, lo inicia y crea una página web sencilla.

   ![Campo de datos de usuario](img/c15.png)

   ![Script de datos de usuario](img/c17.png)

7. Elegí **Lanzar instancia** y luego **Ver todas las instancias**.

   ![Resumen antes de lanzar](img/c18.png)

   ![Lanzamiento en curso](img/c19.png)

   ![Lanzamiento correcto](img/c20.png)

   ![Instancia inicializándose](img/c21.png)

### Tarea 2: Supervisar la instancia

1. En la pestaña **Monitoreo** aparecen las métricas que EC2 envía a **Amazon CloudWatch**. Como la instancia recién se había iniciado, todavía no había datos.

   ![Pestaña Monitoreo](img/c22.png)

   ![Gráfico de uso de CPU](img/c23.png)

   > La supervisión básica envía métricas cada 5 minutos y viene habilitada por defecto. La supervisión detallada (cada 1 minuto) se activa aparte.

2. Esperé a que la instancia estuviera **En ejecución** y con todas las **comprobaciones de estado superadas** (en mi consola aparecieron 3/3).

   ![Comprobaciones de estado superadas](img/c24.png)

3. En **Acciones → Monitoreo y solución de problemas → Obtener captura de pantalla de la instancia** vi la consola de la instancia como si tuviera un monitor conectado. Es útil para diagnosticar problemas cuando no se puede entrar por SSH o RDP.

   ![Menú Obtener captura de pantalla](img/c25.png)

   ![Diagnóstico de la instancia](img/c26.png)

   ![Arranque de Amazon Linux](img/c27.png)

   ![Captura de pantalla de la instancia](img/c28.png)

### Tarea 3: Actualizar el grupo de seguridad y acceder al servidor web

1. Copié la **dirección IPv4 pública** de la instancia y la abrí en otra pestaña del navegador. **La página no cargó**, porque el grupo de seguridad no permitía tráfico entrante en el puerto 80 (HTTP).

   ![Dirección IPv4 pública](img/c29.png)

   ![El servidor no responde](img/c30.png)

2. Fui a **Red y seguridad → Grupos de seguridad**, seleccioné **Web Server security group** y abrí la pestaña **Reglas de entrada**, que estaba vacía.

   ![Grupos de seguridad](img/c31.png)

   ![Reglas de entrada vacías](img/c32.png)

3. Elegí **Editar reglas de entrada → Agregar regla** con esta configuración y guardé:

   | Tipo | Origen |
   |---|---|
   | HTTP (puerto 80) | Anywhere-IPv4 (`0.0.0.0/0`) |

   ![Editar reglas de entrada](img/c33.png)

   ![Agregar regla](img/c34.png)

   ![Regla HTTP](img/c35.png)

   ![Reglas guardadas](img/c36.png)

   ![Regla HTTP activa](img/c37.png)

4. Al recargar la página apareció el mensaje del servidor web:

   ![Hello From Your Web Server!](img/c38.png)

### Tarea 4: Cambiar el tamaño de la instancia y del volumen EBS

**Detener la instancia**

Para cambiar el tipo de instancia, primero hay que detenerla. Una instancia detenida no genera cargos de cómputo, pero sí se sigue cobrando el almacenamiento EBS.

1. Elegí **Estado de la instancia → Detener instancia → Detener** y esperé a que quedara **Detenida**.

   ![Detener instancia](img/c39.png)

   ![Confirmar detención](img/c40.png)

   ![Instancia deteniéndose](img/c41.png)

**Cambiar el tipo de instancia**

2. En **Acciones → Configuración de la instancia → Cambiar tipo de instancia** elegí **`t3.small`**, que tiene el doble de memoria que `t3.micro` (2 GiB en vez de 1 GiB).

   ![Menú Cambiar tipo de instancia](img/c42.png)

   ![Lista de tipos](img/c43.png)

   ![t3.small](img/c44.png)

   ![Comparación y confirmación](img/c45.png)

   ![Tipo cambiado](img/c46.png)

**Aumentar el volumen EBS**

3. En **Elastic Block Store → Volúmenes** seleccioné el volumen de la instancia y elegí **Acciones → Modificar volumen**. Cambié el tamaño de **8 GiB a 10 GiB** y confirmé.

   ![Volúmenes](img/c47.png)

   ![Modificar volumen](img/c48.png)

   ![Tamaño original: 8 GiB](img/c49.png)

   ![Nuevo tamaño: 10 GiB](img/c50.png)

   ![Confirmar modificación](img/c51.png)

   ![Volumen modificándose](img/c52.png)

**Iniciar la instancia**

4. Volví a **Instancias** y elegí **Estado de la instancia → Iniciar instancia**. Ahora corría como `t3.small` y con 10 GiB de disco.

   ![Iniciar instancia](img/c53.png)

   ![Instancia iniciada como t3.small](img/c54.png)

### Tarea 5: Probar la protección de terminación

1. Intenté terminar la instancia con **Estado de la instancia → Terminar (eliminar) instancia**. El cuadro de confirmación ya mostraba la protección como **Habilitado**.

   ![Terminar instancia](img/c55.png)

   ![Protección habilitada](img/c56.png)

2. Al confirmar apareció un error: la instancia **no se pudo terminar** porque tenía activada la protección de terminación.

   ![Error al terminar](img/c57.png)

3. En **Acciones → Configuración de la instancia → Cambiar protección de terminación** desmarqué **Habilitar** y guardé.

   ![Cambiar protección de terminación](img/c58.png)

   ![Protección activada](img/c59.png)

   ![Protección desactivada](img/c60.png)

   ![Protección desactivada correctamente](img/c61.png)

4. Volví a elegir **Terminar (eliminar) instancia**. Esta vez la protección figuraba como **desactivado** y la instancia pasó a **Cerrándose** y luego a **Terminada**.

   ![Terminar instancia](img/c62.png)

   ![Confirmación sin protección](img/c63.png)

   ![Instancia cerrándose](img/c64.png)

   ![Instancia terminada](img/c65.png)

---

## ✅ Resultado

Lancé un servidor web Apache en EC2 con un script de datos de usuario, lo supervisé con CloudWatch, le abrí el puerto 80 mediante su grupo de seguridad, lo escalé de `t3.micro` a `t3.small` con un disco de 10 GiB y comprobé que la protección de terminación impide eliminarlo por accidente.

## 💡 Conceptos clave

- **Datos de usuario:** un script que se ejecuta automáticamente al primer arranque de la instancia. Permite dejar un servidor configurado sin conectarse a él.
- **Grupo de seguridad:** firewall virtual con reglas de entrada y salida. Si no hay una regla que permita un puerto, el tráfico se bloquea (por eso la página no cargaba al principio).
- **Escalado vertical:** para cambiar el tipo de instancia hay que detenerla primero. El volumen EBS, en cambio, se puede agrandar sin detenerla.
- **Detener vs. terminar:** detener apaga la instancia y conserva su disco; terminar la elimina junto con el volumen raíz y no se puede deshacer.
- **Protección de terminación:** evita que una instancia se elimine por error, incluso desde la consola.

## 🔗 Recursos

- [Lanzar una instancia](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/LaunchingAndUsingInstances.html)
- [Tipos de instancias de Amazon EC2](https://aws.amazon.com/ec2/instance-types/)
- [Datos de usuario y scripts de shell](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html)
- [Grupos de seguridad de Amazon EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-security-groups.html)
- [Comprobaciones de estado de las instancias](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html)
- [Cambiar el tipo de instancia](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-resize.html)
- [Protección de terminación](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html#Using_ChangingDisableAPITermination)

---

[Índice](../../README.md) · [Módulo 02 · Linux](../../02-modulo-linux/) ➡️
