# Lab 180 · Configuración de Amazon VPC

> **AWS re/Start · Generation Chile** — Módulo 14 · Servicios de redes de AWS

| | |
|---|---|
| **Servicios** | Amazon VPC (subredes, gateway de internet, tablas de enrutamiento, gateway NAT), Amazon EC2 |
| **Herramientas** | Consola de AWS, EC2 Instance Connect, SSH |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Construir **desde cero** una VPC con una subred pública y una privada:
- un **bastión** en la subred pública, que sirve como punto de entrada;
- un **gateway NAT**, para que la subred privada pueda salir a internet sin quedar expuesta.

**Temas tratados**

- Crear una VPC, sus subredes, el gateway de internet y las tablas de enrutamiento
- Lanzar un servidor bastión en la subred pública
- Crear un gateway NAT para la subred privada
- **Desafío:** lanzar una instancia en la subred privada y llegar a ella a través del bastión

## 🏗️ Arquitectura

![Arquitectura del laboratorio](img/arquitectura.png)

| Recurso | Configuración |
|---|---|
| VPC | `Lab VPC` · 10.0.0.0/16 · nombres de host DNS habilitados |
| Subred pública | `Public Subnet` · 10.0.0.0/24 · us-west-2a · IP pública automática |
| Subred privada | `Private Subnet` · 10.0.2.0/23 · us-west-2a |
| Gateway de internet | `Lab IGW`, conectado a `Lab VPC` |
| Tabla pública | `Public Route Table`: 10.0.0.0/16 → local · 0.0.0.0/0 → `Lab IGW` |
| Tabla privada | `Private Route Table`: 10.0.0.0/16 → local · 0.0.0.0/0 → `Lab NAT gateway` |

---

## 🛠️ Desarrollo

### Tarea 1: Crear la VPC

Creé **`Lab VPC`** con el bloque 10.0.0.0/16 (*Solo la VPC*) y, en *Editar la configuración de VPC*, activé los **nombres de host DNS**, para que las instancias reciban un nombre DNS público.

![Buscar VPC](img/c2.png)

![Sus VPC: solo la predeterminada](img/c3.png)

![Crear VPC: Lab VPC, 10.0.0.0/16](img/c4.png)

![Etiqueta Name](img/c5.png)

![VPC creada](img/c6.png)

![Acciones → Editar la configuración de VPC](img/c7.png)

![Habilitar nombres de host DNS](img/c8.png)

### Tarea 2: Crear las subredes

**Subred pública:** 10.0.0.0/24 en us-west-2a. Le activé la **asignación automática de IP pública**, para que todo lo que se lance ahí sea accesible desde internet.

![Subredes](img/c9.png)

![Crear subred](img/c10.png)

![Public Subnet 10.0.0.0/24](img/c11.png)

![Subred creada](img/c12.png)

![Editar la configuración de la subred](img/c13.png)

![Habilitar IP pública automática](img/c14.png)

![Configuración guardada](img/c15.png)

**Subred privada:** 10.0.2.0/23, con 512 direcciones, para los recursos internos.

![Crear subred privada](img/c16.png)

![Private Subnet 10.0.2.0/23](img/c17.png)

![Subred privada creada](img/c18.png)

![Subredes de Lab VPC](img/c19.png)

### Tarea 3: Crear el gateway de internet

Creé **`Lab IGW`** y lo conecté a `Lab VPC`. Sin esto, la VPC no tiene salida a internet.

![Gateways de internet](img/c20.png)

![Crear Lab IGW](img/c21.png)

![Lab IGW creado (desconectado)](img/c22.png)

![Asociar a una VPC](img/c23.png)

![Conectar a Lab VPC](img/c24.png)

![Lab IGW conectado](img/c25.png)

### Tarea 4: Configurar las tablas de enrutamiento

Renombré la tabla principal como **`Private Route Table`**; por ahora solo tiene la ruta local. Luego creé **`Public Route Table`**, le agregué la ruta **0.0.0.0/0 → Lab IGW** y la asocié a la subred pública. Eso es lo que convierte a una subred en *pública*.

![Renombrar la tabla principal](img/c26.png)

![Private Route Table](img/c27.png)

![Solo ruta local](img/c28.png)

![Crear Public Route Table](img/c29.png)

![Tabla creada](img/c30.png)

![Ruta 0.0.0.0/0 → Lab IGW](img/c31.png)

![Rutas guardadas](img/c32.png)

![Asociaciones de subredes](img/c33.png)

![Asociar Public Subnet](img/c34.png)

![Asociación guardada](img/c35.png)

El **mapa de recursos** muestra cómo queda la VPC:

![Mapa de recursos de Lab VPC](img/c36.png)

### Tarea 5: Lanzar el servidor bastión

**`Bastion Server`**: Amazon Linux 2023 · t3.micro · `Public Subnet` · IP pública habilitada · nuevo grupo de seguridad **`Bastion Security Group`** con SSH (22) abierto.

![Buscar EC2](img/c37.png)

![Instancias](img/c38.png)

![Nombre y AMI](img/c39.png)

![Tipo de instancia y par de claves](img/c40.png)

![Red: Lab VPC, Public Subnet](img/c41.png)

![Bastion Security Group: SSH](img/c42.png)

![Lanzamiento correcto](img/c43.png)

![Bastion Server en ejecución](img/c44.png)

### Tarea 6: Crear el gateway NAT

> **Problema:** primero intenté crear el gateway NAT en el modo de disponibilidad **Regional** (la opción nueva que aparece por defecto). Falló con *"Account … is not authorized to create service-linked role for regional NAT Gateways"*, porque la cuenta del laboratorio no tiene permiso para crear el rol vinculado que necesita ese modo.
>
> ![Buscar NAT](img/c45.png)
>
> ![Gateways NAT](img/c46.png)
>
> ![Crear gateway NAT](img/c47.png)
>
> ![Modo Regional](img/c48.png)
>
> ![Error de permisos](img/c49.png)
>
> **Solución:** cambié al modo **Zonal**, elegí la subred **`Public Subnet`** y asigné una **IP elástica**. Así se creó **`Lab NAT gateway`**.
>
> ![Modo Zonal + IP elástica](img/c50.png)
>
> ![Configuración final](img/c51.png)
>
> ![Lab NAT gateway creado](img/c52.png)

El gateway NAT **debe estar en la subred pública**, porque sale a internet a través del IGW. Después agregué a `Private Route Table` la ruta **0.0.0.0/0 → Lab NAT gateway**.

![Tablas de enrutamiento](img/c53.png)

![Private Route Table](img/c54.png)

![Ruta 0.0.0.0/0 → NAT](img/c55.png)

![Rutas guardadas](img/c56.png)

---

### 🏆 Desafío: instancia privada accesible a través del bastión

Lancé **`Private Instance`** en la subred privada, **sin IP pública**, con estas opciones:

- Grupo de seguridad **`Private Instance SG`**, con SSH permitido solo desde la VPC (10.0.0.0/16).
- Datos de usuario que activan el inicio de sesión con contraseña, solo para este ejercicio:

```bash
#!/bin/bash
# Turn on password authentication for lab challenge
echo 'lab-password' | passwd ec2-user --stdin
sed -i 's|[#]*PasswordAuthentication no|PasswordAuthentication yes|g' /etc/ssh/sshd_config
systemctl restart sshd.service
```

![Buscar EC2](img/c57.png)

![Instancias](img/c58.png)

![Private Instance](img/c59.png)

![AMI y tipo](img/c60.png)

![Sin par de claves](img/c61.png)

![Private Subnet, sin IP pública](img/c62.png)

![Private Instance SG](img/c63.png)

![Almacenamiento](img/c64.png)

![Detalles avanzados](img/c65.png)

![Datos de usuario](img/c66.png)

![Lanzada](img/c67.png)

![Bastión e instancia privada](img/c68.png)

Me conecté al bastión con EC2 Instance Connect:

![EC2](img/c69.png)

![Bastion Server](img/c70.png)

![Conectar](img/c71.png)

![Sesión en el bastión](img/c72.png)

> **Problema:** en la regla SSH de `Private Instance SG` había escrito el origen **`0.0.0.0/16`** en vez de **`10.0.0.0/16`**. Ese rango no incluye al bastión (10.0.0.37), así que la instancia privada no aceptaba su conexión.
>
> **Solución:** edité la regla de entrada y dejé el origen en **10.0.0.0/16**.
>
> ![Buscar EC2](img/c73.png)
>
> ![Origen corregido a 10.0.0.0/16](img/c73err.png)

Volví a entrar al bastión y desde ahí me conecté por SSH a la IP privada **10.0.2.227**. El primer intento fue *Permission denied* porque me equivoqué en la contraseña. Con la contraseña correcta, entré.

```bash
ssh 10.0.2.227
```

![Conectar al bastión](img/c74.png)

![SSH desde el bastión a la instancia privada](img/c75.png)

Por último probé la salida a internet desde la instancia privada:

```bash
ping -c 3 amazon.com
```

![ping amazon.com](img/c76.png)

![Sesión completa](img/c77.png)

El nombre se **resolvió** (98.82.161.185), pero el ping terminó con **100 % de pérdida**. Ese resultado no prueba que el NAT falle, porque **amazon.com no responde a ICMP**. Para comprobar la salida conviene usar TCP, por ejemplo `curl -I https://aws.amazon.com`, o hacer ping a un host que sí responda.

---

## ✅ Resultado

Construí una VPC completa a mano:
- **Subred pública:** tiene salida a internet por el IGW y aloja el bastión.
- **Subred privada:** sale a internet por un gateway NAT.

En el desafío llegué a una instancia sin IP pública saltando por el bastión. Además dejé documentados dos tropiezos reales: el modo Regional del NAT no estaba permitido en la cuenta, y un CIDR mal escrito en el grupo de seguridad bloqueaba al bastión.

## 💡 Conceptos clave

- **Subred pública y subred privada:** la diferencia está en la tabla de enrutamiento. Una subred es pública si tiene una ruta 0.0.0.0/0 hacia un IGW.
- **Gateway NAT:** permite que los recursos privados inicien conexiones hacia internet sin aceptar conexiones entrantes. Va en una subred pública y usa una IP elástica.
- **Bastión (*jump host*):** es el único punto de entrada SSH desde internet. Las instancias privadas solo aceptan SSH desde dentro de la VPC.
- **Bloques CIDR:** 10.0.0.0/24 tiene 256 direcciones y 10.0.2.0/23 tiene 512. Un error de un dígito (0.0.0.0/16 en vez de 10.0.0.0/16) cambia por completo a quién se le permite el acceso.
- **ICMP:** muchos sitios lo bloquean, así que un ping fallido no siempre indica un problema de red.

## 🔗 Recursos

- [¿Qué es Amazon VPC?](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [Gateways NAT](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)
- [Tablas de enrutamiento](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Route_Tables.html)
- [Conexión a instancias privadas mediante un bastión](https://docs.aws.amazon.com/whitepapers/latest/linux-bastion-hosts-on-aws/architecture.html)

---

⬅️ [Lab 179 · Migración a Amazon RDS](../../13-modulo-servicios-de-bases-de-datos/01-lab-179-migracion-a-amazon-rds/) · [Índice](../../README.md) · [Lab 181 · Solución de problemas de una VPC](../02-lab-181-solucion-de-problemas-de-una-vpc/) ➡️
