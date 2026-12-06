# Lab 188 · Administración de recursos mediante etiquetado

> **AWS re/Start · Generation Chile** — Módulo 17 · Administración del consumo de recursos

| | |
|---|---|
| **Servicios** | Amazon EC2 (etiquetas), AWS CLI, AWS SDK para PHP |
| **Herramientas** | PuTTY (SSH), consultas JMESPath (`--query`), `nano`, scripts `stopinator.php` y `terminate-instances.php` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Usar **etiquetas** (`Project`, `Environment`, `Version`…) para encontrar, modificar, detener e iniciar grupos de instancias, y aplicar una política de **"etiqueta o terminación"** sobre las instancias que no cumplen.

## 🏗️ Arquitectura

En la subred pública están la **Command Host** y la NAT. En la subred privada hay varias instancias etiquetadas por proyecto y entorno.

![Arquitectura](img/arquitectura.png)

> Omití la captura del panel de credenciales del laboratorio porque mostraba las claves.

---

## 🛠️ Desarrollo

### Tarea 1: Usar etiquetas para administrar recursos

Me conecté a la **Command Host** por SSH y fui afinando la consulta de instancias del proyecto **ERPSystem**:

```bash
# Todas las instancias del proyecto
aws ec2 describe-instances --filter "Name=tag:Project,Values=ERPSystem"

# Solo los ID
... --query 'Reservations[*].Instances[*].InstanceId'

# ID, zona de disponibilidad y etiquetas como columnas
... --query 'Reservations[*].Instances[*].{ID:InstanceId,AZ:Placement.AvailabilityZone,
     Project:Tags[?Key==`Project`] | [0].Value,
     Environment:Tags[?Key==`Environment`] | [0].Value,
     Version:Tags[?Key==`Version`] | [0].Value}'

# Solo las de desarrollo
aws ec2 describe-instances --filter "Name=tag:Project,Values=ERPSystem" "Name=tag:Environment,Values=development" --query ...
```

![Captura 2](img/c2.png)

![Captura 3](img/c3.png)

![Captura 4](img/c4.png)

![Captura 5](img/c5.png)

![Captura 6](img/c6.png)

![Captura 7](img/c7.png)

![Captura 8](img/c8.png)

![Captura 9](img/c9.png)

![Captura 10](img/c10.png)

**Cambiar etiquetas en bloque:** el script `change-resource-tags.sh` busca las instancias de desarrollo y les pone `Version = 1.1` con `aws ec2 create-tags`:

```bash
ids=$(aws ec2 describe-instances --filter "Name=tag:Project,Values=ERPSystem" "Name=tag:Environment,Values=development" --query 'Reservations[*].Instances[*].InstanceId' --output text)
aws ec2 create-tags --resources $ids --tags 'Key=Version,Value=1.1'
```

![Captura 11](img/c11.png)
![Captura 11b](img/c11b.png)
![Captura 12](img/c12.png)

![Captura 13](img/c13.png)

### Tarea 2: Detener e iniciar recursos por etiqueta

El script **`stopinator.php`**, hecho con el SDK de PHP, detiene (o inicia, con `-s`) todas las instancias que coinciden con las etiquetas indicadas:

```bash
./stopinator.php -t"Project=ERPSystem;Environment=development"      # detener
./stopinator.php -t"Project=ERPSystem;Environment=development" -s   # iniciar
```

Identificó las 2 instancias de desarrollo. El aviso `PHP Notice: Array to string conversion` es solo una advertencia del script y no afectó el resultado.

![Captura 14](img/c14.png)

![Captura 15](img/c15.png)

![Captura 16](img/c16.png)

![Captura 17](img/c17.png)

![Captura 18](img/c18.png)

![Captura 19](img/c19.png)

![Captura 20](img/c20.png)

![Captura 21](img/c21.png)

### Tarea 3: 🏆 Desafío: "etiqueta o terminación"

La política exige que toda instancia de la subred privada tenga la etiqueta **`Environment`**; las que no la tengan se terminan. Para probarla, **quité la etiqueta `Environment`** a una instancia desde la consola:

![Captura 22](img/c22.png)

![Captura 23](img/c23.png)

![Captura 24](img/c24.png)

![Captura 25](img/c25.png)

![Captura 26](img/c26.png)

![Captura 27](img/c27.png)

![Captura 28](img/c28.png)

![Captura 29](img/c29.png)

Revisé el script `terminate-instances.php`: recorre las instancias de la subred, guarda las que no tienen `Environment` y las termina. Luego lo ejecuté con el ID de la subred privada:

```bash
./terminate-instances.php -region us-west-2 -subnetid <subnet-id>
```

> En mi ejecución pasé `-region us-west-2a`, que es una **zona** y no una región. El script igual revisó todas las instancias y terminó la que no cumplía, pero lo correcto es indicar la región (`us-west-2`).

![Captura 29b](img/c29b.png)
![Captura 30](img/c30.png)

![Captura 31](img/c31.png)

![Captura 32](img/c32.png)

![Captura 33](img/c33.png)

---

## ✅ Resultado

Con etiquetas y consultas `--query` filtré instancias por proyecto, entorno y versión, actualicé la versión en bloque, detuve e inicié el entorno de desarrollo con un solo comando, y apliqué una política que **terminó automáticamente** la instancia sin etiqueta `Environment`.

## 💡 Conceptos clave

- **Etiquetas:** son pares clave–valor que permiten organizar recursos, filtrarlos, asignar costos y automatizar tareas.
- **`--filter` y `--query`:**
  - `--filter` reduce los recursos que devuelve la API.
  - `--query`, con sintaxis **JMESPath**, da forma a la salida, por ejemplo `Tags[?Key==\`Project\`] | [0].Value`.
- **Automatización por etiquetas:** encender y apagar entornos de desarrollo fuera del horario laboral ahorra costos. Para eso existe *Instance Scheduler on AWS*.
- **Cumplimiento del etiquetado:** se puede exigir con scripts, con AWS Config (`required-tags`, visto en el lab 186) o con *Tag Policies* de AWS Organizations.

## 🔗 Recursos

- [Etiquetar recursos de Amazon EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Using_Tags.html)
- [Filtrar la salida de la AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-filter.html)
- [Prácticas recomendadas de etiquetado](https://docs.aws.amazon.com/whitepapers/latest/tagging-best-practices/tagging-best-practices.html)

---

⬅️ [Lab 187 · Trabajo con AWS CloudTrail](../../16-modulo-monitoreo-y-seguridad/02-lab-187-trabajo-con-aws-cloudtrail/) · [Índice](../../README.md) · [Lab 189 · Optimizar la utilización](../02-lab-189-optimizar-la-utilizacion/) ➡️
