# Lab 172 · Ejercicio de instancia EC2 (desafío)

> **AWS re/Start · Generation Chile** — Módulo 10 · Servidores

| | |
|---|---|
| **Servicios** | Amazon VPC (subred, gateway de internet, tabla de rutas, grupo de seguridad), Amazon EC2, EC2 Instance Connect |
| **Sistema operativo** | Amazon Linux 2023 |
| **Servidor web** | Apache (`httpd`) |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Laboratorio de desafío, sin instrucciones paso a paso: construir desde cero una red en AWS y publicar en ella una página web servida por una instancia EC2.

**Requisitos del desafío**

- Crear una **VPC** y una **subred** nuevas, con asignación automática de IP pública.
- Lanzar una instancia **Amazon Linux** de tipo T3 (menor que *medium*).
- Instalar e iniciar `httpd` mediante **datos de usuario**.
- Permitir la conexión por **SSH** (EC2 Instance Connect) y el tráfico **HTTP**.
- Publicar una página `projects.html` con mi nombre y comprobarla en el navegador.

## 🏗️ Recursos creados

| Recurso | Nombre | Configuración |
|---|---|---|
| VPC | `mi-vpc-desafio` | `10.0.0.0/16` |
| Subred | `mi-subred-publica` | `10.0.1.0/24` en us-west-2a |
| Gateway de internet | `mi-igw` | Conectada a `mi-vpc-desafio` |
| Tabla de rutas | Principal de `mi-vpc-desafio` | `0.0.0.0/0` → `mi-igw` |
| Grupo de seguridad | `mi-sg-web-publico` | Entrada: SSH (22) y HTTP (80) |
| Instancia EC2 | `instancia-web-desafio` | `t3.micro`, Amazon Linux 2023 |

---

## 🛠️ Desarrollo

### 1. Crear la VPC

En **VPC → Sus VPC → Crear VPC** elegí **Solo la VPC**, con el nombre `mi-vpc-desafio` y el bloque CIDR `10.0.0.0/16`.

![Buscar VPC](img/c1.png)

![Panel de VPC](img/c2.png)

![Asistente Crear VPC](img/c3.png)

![Solo la VPC, 10.0.0.0/16](img/c4.png)

![Etiqueta y crear](img/c5.png)

![VPC creada](img/c6.png)

### 2. Crear la subred pública

En **Subredes → Crear subred** seleccioné `mi-vpc-desafio` y creé `mi-subred-publica` con el bloque `10.0.1.0/24`.

![Subredes existentes](img/c7.png)

![Elegir la VPC](img/c8.png)

![Configurar la subred](img/c9.png)

![Crear subred](img/c10.png)

![Subred creada](img/c11.png)

### 3. Crear y conectar la gateway de internet

Creé `mi-igw` y, en **Acciones → Conectar a la VPC**, la asocié a `mi-vpc-desafio`. Su estado pasó de *Detached* a *Attached*.

![Gateways de internet](img/c12.png)

![Crear mi-igw](img/c13.png)

![Gateway creada (desconectada)](img/c14.png)

![Acciones → Conectar a la VPC](img/c15.png)

![Elegir la VPC](img/c16.png)

![Gateway conectada](img/c17.png)

### 4. Tabla de rutas

Al principio edité la tabla de rutas de la **VPC predeterminada**, que ya tenía salida a internet, en lugar de la de mi VPC.

![Tabla de rutas de la VPC predeterminada](img/c18.png)

![Editar rutas](img/c19.png)

![Rutas](img/c20.png)

![Rutas guardadas](img/c21.png)

![Asociaciones de subredes](img/c22.png)

Luego revisé **Sus VPC** y pasé a la tabla de rutas de `mi-vpc-desafio`. Ahí asocié de forma explícita `mi-subred-publica`.

![Sus VPC](img/c23.png)

![Tabla de rutas de mi-vpc-desafio](img/c24.png)

![Sin asociaciones](img/c25.png)

![Asociar mi-subred-publica](img/c26.png)

![Asociación guardada](img/c27.png)

> En este punto la tabla de rutas de mi VPC **todavía no tenía una ruta hacia la gateway de internet**. Lo detecté más adelante (ver *Problemas encontrados*).

### 5. Crear el grupo de seguridad

Creé un grupo de seguridad en `mi-vpc-desafio` con dos reglas de entrada: **SSH (22)** y **HTTP (80)** desde `0.0.0.0/0`.

![Grupos de seguridad](img/c28.png)

![Reglas SSH y HTTP](img/c29.png)

![Crear grupo de seguridad](img/c30.png)

El primer nombre que usé, `sg-web-publico`, fue rechazado: **los nombres de grupos de seguridad no pueden empezar con `sg-`**, porque ese prefijo lo usa AWS para los ID. Lo cambié a `mi-sg-web-publico`.

![Error: el nombre no puede empezar con sg-](img/c31.png)

![Nombre corregido](img/c32.png)

![Grupo de seguridad creado](img/c33.png)

### 6. Lanzar la instancia

| Opción | Valor |
|---|---|
| Nombre | `instancia-web-desafio` |
| AMI | Amazon Linux 2023 |
| Tipo | `t3.micro` |
| Par de claves | Continuar sin un par de claves |
| Red | `mi-vpc-desafio` / `mi-subred-publica` |
| IP pública automática | Habilitar |
| Grupo de seguridad | `mi-sg-web-publico` |

![Buscar EC2](img/c34.png)

![Instancias](img/c35.png)

![Nombre y AMI](img/c36.png)

![AMI](img/c37.png)

![Tipo y par de claves](img/c38.png)

![Red y grupo de seguridad](img/c39.png)

![Detalles avanzados](img/c40.png)

En **Datos de usuario** agregué el script para instalar y activar Apache:

```bash
#!/bin/bash
yum update -y
yum install -y httpd
systemctl start httpd
systemctl enable httpd
```

![Datos de usuario](img/c41.png)

![Lanzando](img/c42.png)

![Lanzamiento correcto](img/c43.png)

![Instancia en ejecución](img/c44.png)

---

## 🔧 Problemas encontrados y cómo los resolví

### Problema 1: no podía conectarme a la instancia

Al intentar conectar con EC2 Instance Connect, la consola advirtió que la instancia no estaba en una subred pública, y la conexión falló.

![Aviso al conectar](img/c45.png)

![Error de conexión](img/c46.png)

**Causa:** la tabla de rutas de `mi-vpc-desafio` solo tenía la ruta `local`. Sin una ruta hacia la gateway de internet, la subred no es realmente pública, aunque la instancia tenga IP pública.

**Solución:** agregué la ruta **`0.0.0.0/0` → `mi-igw`** a la tabla de rutas de mi VPC.

![Ruta a la gateway de internet agregada](img/c47.png)

Después detuve e inicié la instancia y la conexión funcionó.

![Instancia detenida](img/c48.png)

![Instancia iniciada](img/c49.png)

![Conectar](img/c50.png)

![Conectada](img/c51.png)

### Problema 2: Apache no estaba instalado

Ya conectada, `systemctl status httpd` respondió que **el servicio no existía**.

**Causa:** los datos de usuario se ejecutan **solo en el primer arranque**. En ese momento la instancia no tenía salida a internet (Problema 1), así que `yum` no pudo descargar Apache.

**Solución:** lo instalé, inicié y habilité a mano:

```bash
sudo yum update -y
sudo yum install -y httpd
sudo systemctl start httpd
sudo systemctl enable httpd
```

![httpd no encontrado e instalación](img/c55.png)

![Instalación de httpd](img/c54.png)

---

### 7. Publicar la página `projects.html`

Creé la página directamente en la carpeta del servidor web con `sudo tee`:

```bash
sudo tee /var/www/html/projects.html <<EOF
<!DOCTYPE html>
<html>
<head>
    <title>Desafío AWS</title>
</head>
<body>
    <h1>Marcela Huaiquil</h1>
    <p>Desafío completado: Creación de VPC, Subred, IGW e Instancia EC2 con Apache.</p>
</body>
</html>
EOF
```

![Iniciar Apache y crear projects.html](img/c53.png)

Al abrir `http://<IP-pública>/projects.html` en el navegador, se mostró la página:

![Página projects.html publicada](img/c52.png)

**En otra sesión del laboratorio** repetí el ejercicio con una instancia nueva y edité el archivo con `nano`. En esa versión quedó una línea `EOF` sobrante dentro del HTML, que se ve al final de la página.

```bash
sudo nano /var/www/html/projects.html
```

![Editar con nano](img/a1.png)

![Página con la línea EOF sobrante](img/a2.png)

---

## ✅ Resultado

Construí una red completa en AWS (VPC, subred, gateway de internet, tabla de rutas y grupo de seguridad), lancé una instancia EC2 en ella y publiqué una página web con Apache. Por el camino diagnostiqué y resolví dos problemas reales de conectividad y configuración.

## 💡 Conceptos clave

- **Una subred es pública solo si su tabla de rutas tiene `0.0.0.0/0` hacia una gateway de internet.** La IP pública de la instancia no basta.
- **Crear una gateway de internet no es suficiente:** hay que conectarla a la VPC **y** agregar la ruta.
- **Los datos de usuario se ejecutan una sola vez**, en el primer arranque. Si fallan, hay que corregir a mano o lanzar una instancia nueva.
- **Grupos de seguridad:** SSH (22) para administrar y HTTP (80) para el sitio. Sus nombres no pueden empezar con `sg-`.
- **Diagnóstico ordenado:** primero la red (rutas, gateway, grupo de seguridad) y después el servicio (`systemctl status`).

## 🔗 Recursos

- [Lanzar una instancia](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/LaunchingAndUsingInstances.html)
- [Instalar un servidor web en una instancia EC2](https://docs.aws.amazon.com/linux/al2023/ug/ec2-lamp-amazon-linux-2023.html)
- [Conectarse con EC2 Instance Connect](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-linux-inst-eic.html)
- [Datos de usuario y scripts de shell](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html)
- [Gateways de internet](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

---

⬅️ [Lab 171 · Creación de instancias EC2](../02-lab-171-creacion-de-instancias-ec2/) · [Índice](../../README.md) · [Lab 173 · Solución de problemas al crear una instancia](../04-lab-173-solucion-de-problemas-al-crear-instancias/) ➡️
