# Lab 189 · Optimizar la utilización

> **AWS re/Start · Generation Chile** — Módulo 17 · Administración del consumo de recursos

| | |
|---|---|
| **Servicios** | Amazon EC2, Amazon RDS, AWS Pricing Calculator |
| **Herramientas** | PuTTY (SSH), AWS CLI, `yum` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Tras la migración a RDS del lab 179, la instancia de la cafetería seguía pagando por una **base de datos local que ya no se usaba** y por un tamaño de instancia mayor al necesario. La tarea era:

1. **Desinstalar MariaDB** de `CafeInstance`.
2. **Reducir la instancia** de t3.small a **t3.micro**.
3. **Estimar el ahorro** con la **AWS Pricing Calculator**.

## 🏗️ Arquitectura

![Antes y después de la optimización](img/arquitectura.png)

> Omití el panel de credenciales y las capturas de `aws configure` porque mostraban las claves.

---

## 🛠️ Desarrollo

### Tarea 1: Optimizar la instancia EC2

**1.1 Desinstalar la base de datos local:** me conecté por SSH a `CafeInstance` (web-server) con PuTTY:

![Captura 8](img/c8.png)

![Captura 9](img/c9.png)

![Captura 10](img/c10.png)

![Captura 11](img/c11.png)

![Captura 12](img/c12.png)

![Captura 13](img/c13.png)

```bash
sudo systemctl stop mariadb
sudo yum -y remove mariadb-server
```

![Captura 18](img/c18.png)

![Captura 19](img/c19.png)

**1.2 Cambiar el tipo de instancia** desde **CLI Host** con la AWS CLI. Hay que detener la instancia, cambiar el atributo y volver a iniciarla:

```bash
aws ec2 describe-instances --filters "Name=tag:Name,Values=CafeInstance" \
  --query "Reservations[*].Instances[*].InstanceId"
aws ec2 stop-instances --instance-ids <id>
aws ec2 modify-instance-attribute --instance-id <id> --instance-type "{\"Value\": \"t3.micro\"}"
aws ec2 start-instances --instance-ids <id>
aws ec2 describe-instances --instance-ids <id> \
  --query "Reservations[*].Instances[*].[InstanceType,PublicDnsName,PublicIpAddress,State.Name]"
```

![Captura 15](img/c15.png)

![Captura 16](img/c16.png)
![Captura 20](img/c20.png)

![Captura 21](img/c21.png)

![Captura 22](img/c22.png)

![Captura 23](img/c23.png)

![Captura 24](img/c24.png)

![Captura 25](img/c25.png)

El sitio siguió funcionando con la instancia más pequeña:

![Captura 26](img/c26.png)

### Tarea 2: Estimar el ahorro con la AWS Pricing Calculator

**2.1 Costo actual:**
- EC2 t3.small con 40 GB de gp2.
- RDS for MariaDB db.t3.micro con 20 GB.

![Captura 27](img/c27.png)

![Captura 28](img/c28.png)

![Captura 29](img/c29.png)

![Captura 30](img/c30.png)

![Captura 31](img/c31.png)

![Captura 32](img/c32.png)

![Captura 33](img/c33.png)

![Captura 34](img/c34.png)

![Captura 35](img/c35.png)

![Captura 36](img/c36.png)

![Captura 37](img/c37.png)

![Captura 38](img/c38.png)

![Captura 39](img/c39.png)

![Captura 40](img/c40.png)

![Captura 41](img/c41.png)

![Captura 42](img/c42.png)

![Captura 43](img/c43.png)

![Captura 44](img/c44.png)

**Exportar y guardar la estimación:** la exporté en CSV y la guardé con un enlace público.

![Captura 45](img/c45.png)

![Captura 46](img/c46.png)

![Captura 47](img/c47.png)

![Captura 48](img/c48.png)

![Captura 49](img/c49.png)

**2.2 Costo optimizado:** edité el servicio de EC2 para usar **t3.micro con 20 GB**:

![Captura 50](img/c50.png)

![Captura 51](img/c51.png)

![Captura 52](img/c52.png)

![Captura 53](img/c53.png)

![Captura 54](img/c54.png)

![Captura 55](img/c55.png)

![Captura 56](img/c56.png)

![Captura 57](img/c57.png)

![Captura 58](img/c58.png)

![Captura 59](img/c59.png)

| Servicio | Antes (mensual) | Después (mensual) |
|---|---|---|
| Amazon EC2 | 19,18 USD (t3.small, 40 GB) | **9,59 USD** (t3.micro, 20 GB) |
| Amazon RDS for MariaDB | 69,57 USD | 69,57 USD |
| **Total mensual** | **88,75 USD** | **79,16 USD** |
| **Total a 12 meses** | 1065,00 USD | **949,92 USD** |

**Ahorro: 9,59 USD al mes, unos 115 USD al año (≈ 11 %).** Toda la reducción viene de la instancia EC2, cuyo costo baja a la mitad.

---

## ✅ Resultado

Eliminé el software que sobraba (MariaDB local), ajusté el tamaño de la instancia a su carga real y cuantifiqué el impacto económico con una estimación que se puede compartir.

## 💡 Conceptos clave

- **Ajuste de tamaño (*rightsizing*):** elegir el tipo de instancia según el uso real. Para eso sirven CloudWatch y **AWS Compute Optimizer**.
- **Cambiar el tipo de instancia** exige detenerla, en el caso de las instancias respaldadas por EBS.
- **Quitar lo que sobra:** después de una migración hay que limpiar servicios, discos y bases de datos que quedaron sin uso.
- **AWS Pricing Calculator:** permite comparar escenarios antes y después, y exportarlos en CSV, PDF o JSON, o compartirlos con un enlace.

## 🔗 Recursos

- [Cambiar el tipo de instancia](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-resize.html)
- [AWS Pricing Calculator](https://calculator.aws/)
- [AWS Compute Optimizer](https://docs.aws.amazon.com/compute-optimizer/latest/ug/what-is-compute-optimizer.html)

---

⬅️ [Lab 188 · Administración de recursos mediante etiquetado](../01-lab-188-administracion-de-recursos-con-etiquetas/) · [Índice](../../README.md) · [Lab 190 · Automatización con CloudFormation](../../18-modulo-implementacion-automatica-y-repetible/01-lab-190-automatizacion-con-cloudformation/) ➡️
