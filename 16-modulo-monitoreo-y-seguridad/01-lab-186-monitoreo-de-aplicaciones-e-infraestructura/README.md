# Lab 186 · Monitoreo de aplicaciones e infraestructura

> **AWS re/Start · Generation Chile** — Módulo 16 · Monitoreo y seguridad

| | |
|---|---|
| **Servicios** | Amazon CloudWatch (agente, Logs, métricas, alarmas), AWS Systems Manager (Run Command, Parameter Store), Amazon EventBridge, Amazon SNS, AWS Config |
| **Herramientas** | Consola de AWS |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Monitorear un servidor web en EC2 con varias herramientas:

- Instalar el **agente de CloudWatch** con Systems Manager, sin conectarse a la instancia.
- Enviar los **registros de Apache** a CloudWatch Logs y crear un filtro de métricas para los errores **404**.
- Crear una **alarma** que avise por correo.
- Revisar las **métricas del sistema** que recopila el agente.
- Recibir **notificaciones en tiempo real** cuando la instancia se detiene o se termina, con EventBridge.
- Auditar el **cumplimiento** de la infraestructura con **AWS Config**.

---

## 🛠️ Desarrollo

### Tarea 1: Instalar el agente de CloudWatch

![Systems Manager → Run Command → instancia con agente → Parameter Store](img/diagrama1.png)

**1.1 Instalar con Run Command:** usé el documento **`AWS-ConfigureAWSPackage`** con *Action = Install*, *Name = AmazonCloudWatchAgent* y *Version = latest*, sobre la instancia **Web Server**.

![Captura 2](img/c2.png)

![Captura 3](img/c3.png)

![Captura 4](img/c4.png)

![Captura 5](img/c5.png)

![Captura 6](img/c6.png)

![Captura 7](img/c7.png)

![Captura 8](img/c8.png)

![Captura 9](img/c9.png)

![Captura 10](img/c10.png)

![Captura 11](img/c11.png)

![Captura 12](img/c12.png)

En la salida, el paso de Windows (`createDownloadFolder`) aparece como *omitido por precondiciones no cumplidas*. Es lo esperado en una instancia Linux. El paso 2 terminó con **"Successfully installed … AmazonCloudWatchAgent"**.

![Captura 13](img/c13.png)

![Captura 14](img/c14.png)

![Captura 15](img/c15.png)

**1.2 Guardar la configuración en Parameter Store:** creé el parámetro **`Monitor-Web-Server`** con el JSON de configuración del agente. Indica qué recopilar:

- **Registros:** `/var/log/httpd/access_log` → grupo `HttpAccessLog`, y `/var/log/httpd/error_log` → grupo `HttpErrorLog`.
- **Métricas:** CPU, disco (`used_percent`, `inodes_free`), E/S de disco, memoria y swap, cada 10 segundos.

![Captura 16](img/c16.png)

![Captura 17](img/c17.png)

![Captura 18](img/c18.png)

![Captura 19](img/c19.png)

![Captura 20](img/c20.png)

**1.3 Iniciar el agente:** con Run Command ejecuté **`AmazonCloudWatch-ManageAgent`** con *Action = configure*, *Mode = ec2*, *Optional Configuration Source = ssm*, *Optional Configuration Location = Monitor-Web-Server* y *Optional Restart = yes*.

![Captura 21](img/c21.png)

![Captura 22](img/c22.png)

![Captura 23](img/c23.png)

![Captura 24](img/c24.png)

![Captura 25](img/c25.png)

![Captura 26](img/c26.png)

![Captura 27](img/c27.png)

![Captura 28](img/c28.png)

![Captura 29](img/c29.png)

![Captura 30](img/c30.png)

![Captura 31](img/c31.png)

![Captura 32](img/c32.png)

![Captura 33](img/c33.png)

### Tarea 2: Supervisar los registros de la aplicación

Abrí el sitio y luego una página inexistente (`/start`) para generar errores **404**.

![Captura 35](img/c35.png)

![Captura 36](img/c36.png)

En **CloudWatch → Grupos de registros** ya aparecían `HttpAccessLog` y `HttpErrorLog`, con un flujo por cada ID de instancia:

![Captura 37](img/c37.png)

![Captura 38](img/c38.png)

![Captura 39](img/c39.png)

![Captura 40](img/c40.png)

![Captura 41](img/c41.png)

![Captura 42](img/c42.png)

![Captura 43](img/c43.png)

![Registros → filtro de métricas → alarma → SNS](img/diagrama2.png)

**Filtro de métricas:** con el patrón

```
[ip, id, user, timestamp, request, status_code=404, size]
```

CloudWatch interpreta cada línea del log de Apache como columnas y cuenta solo las que tienen `status_code = 404`. Lo probé con los registros reales y luego lo guardé así:

| Opción | Valor |
|---|---|
| Nombre del filtro | `404Errors` |
| Espacio de nombres | `LogMetrics` |
| Métrica | `404Errors` |
| Valor de la métrica | 1 |

![Captura 44](img/c44.png)

![Captura 45](img/c45.png)

![Captura 46](img/c46.png)

![Captura 47](img/c47.png)

![Captura 48](img/c48.png)

![Captura 49](img/c49.png)

![Captura 50](img/c50.png)

![Captura 51](img/c51.png)

![Captura 52](img/c52.png)

![Captura 53](img/c53.png)

![Captura 54](img/c54.png)

![Captura 55](img/c55.png)

![Captura 56](img/c56.png)

![Captura 57](img/c57.png)
![Captura 57b](img/c57b.png)

**Alarma `404 Errors`:** se dispara cuando la *Suma* de `404Errors` es **≥ 5 en 1 minuto**. Envía el aviso al tema nuevo `Default_CloudWatch_Alarms_Topic`, con suscripción por correo, que confirmé.

![Captura 58](img/c58.png)

![Captura 59](img/c59.png)

![Captura 60](img/c60.png)

![Captura 61](img/c61.png)

![Captura 62](img/c62.png)

![Captura 63](img/c63.png)

![Captura 64](img/c64.png)

![Captura 65](img/c65.png)

![Captura 66](img/c66.png)

![Captura 67](img/c67.png)

![Captura 68](img/c68.png)

![Captura 69](img/c69.png)

![Captura 70](img/c70.png)

![Captura 71](img/c71.png)

**Prueba:** abrí varias URL que no existen (`/start1` … `/start5`). La alarma pasó a **ALARM** y llegó el correo *ALARM: "404 Errors"*.

![Captura 72](img/c72.png)

![Captura 73](img/c73.png)

![Captura 74](img/c74.png)

![Captura 75](img/c75.png)

![Captura 76](img/c76.png)

![Captura 77](img/c77.png)

![Captura 78](img/c78.png)

![Captura 79](img/c79.png)

### Tarea 3: Supervisar las métricas de la instancia

![Agente → métricas → gráficos y alarmas](img/diagrama3.png)

En la pestaña **Monitoreo** de EC2 están las métricas básicas: CPU, red y créditos. El agente agrega en **CloudWatch → Métricas → CWAgent** las métricas que EC2 no puede ver desde fuera: **disco** (`disk_used_percent`, `disk_inodes_free`) y **memoria/swap** (`mem_used_percent`, `swap_used_percent`).

![Captura 80](img/c80.png)

![Captura 81](img/c81.png)

![Captura 82](img/c82.png)

![Captura 83](img/c83.png)

![Captura 84](img/c84.png)

![Captura 85](img/c85.png)

![Captura 86](img/c86.png)

![Captura 87](img/c87.png)

![Captura 88](img/c88.png)

![Captura 89](img/c89.png)

![Captura 90](img/c90.png)

![Captura 91](img/c91.png)

![Captura 92](img/c92.png)

![Captura 93](img/c93.png)

![Captura 94](img/c94.png)

![Captura 95](img/c95.png)

### Tarea 4: Crear notificaciones en tiempo real

![EC2 → EventBridge → SNS](img/diagrama4.png)

En **EventBridge** creé la regla **`Instance_Stopped_Terminated`**. El patrón de evento es *EC2 Instance State-change Notification* con los estados `stopped` y `terminated`, y el destino es el tema SNS `Default_CloudWatch_Alarms_Topic`.

> En los permisos del destino **desmarqué "Usar el rol de ejecución"**: la cuenta del laboratorio no permite crear ese rol. Para publicar en SNS basta con que EventBridge tenga permiso en la política del tema.

![Captura 96](img/c96.png)

![Captura 97](img/c97.png)

![Captura 98](img/c98.png)

![Captura 99](img/c99.png)

![Captura 100](img/c100.png)

![Captura 101](img/c101.png)

![Captura 102](img/c102.png)

![Captura 103](img/c103.png)

![Captura 104](img/c104.png)

![Captura 105](img/c105.png)

![Captura 106](img/c106.png)

![Desmarcar "Usar el rol de ejecución"](img/c107.png)

![Captura 108](img/c108.png)

![Captura 109](img/c109.png)

![Captura 110](img/c110.png)

![Captura 111](img/c111.png)

![Captura 112](img/c112.png)

![Captura 113](img/c113.png)

![Captura 114](img/c114.png)

![Captura 115](img/c115.png)

![Captura 116](img/c116.png)

Para probar la regla **detuve la instancia** Web Server. Llegó el correo *AWS Notification Message* con el evento `"state": "stopped"`.

![Captura 117](img/c117.png)

![Captura 118](img/c118.png)

![Captura 119](img/c119.png)

![Captura 120](img/c120.png)

![Captura 121](img/c121.png)

![Captura 122](img/c122.png)

### Tarea 5: Supervisar el cumplimiento con AWS Config

Activé **AWS Config** con la *configuración con un clic* y agregué dos reglas administradas:

| Regla | Qué revisa | Resultado |
|---|---|---|
| **`required-tags`** (`tag1Key = project`) | Que los recursos tengan la etiqueta `project` | La instancia web cumple; muchos recursos (subredes, SG, VPC, rutas…) no cumplen |
| **`ec2-volume-inuse-check`** (`deleteOnTermination`) | Que los volúmenes EBS estén asociados a una instancia | 1 volumen no conforme (sin asociar) |

![Captura 123](img/c123.png)

![Captura 124](img/c124.png)

![Captura 125](img/c125.png)

![Captura 126](img/c126.png)

![Captura 127](img/c127.png)

![Captura 128](img/c128.png)

![Captura 129](img/c129.png)

![Captura 130](img/c130.png)

![Captura 131](img/c131.png)

![Captura 132](img/c132.png)

![Captura 133](img/c133.png)

![Captura 134](img/c134.png)

![Captura 135](img/c135.png)

![Captura 136](img/c136.png)

![Captura 137](img/c137.png)

![Captura 138](img/c138.png)

![Captura 139](img/c139.png)

![Captura 140](img/c140.png)

![Captura 141](img/c141.png)

![Captura 142](img/c142.png)

![Captura 143](img/c143.png)

![Captura 144](img/c144.png)

![Captura 145](img/c145.png)

![Captura 146](img/c146.png)

![Captura 147](img/c147.png)

![Captura 148](img/c148.png)

![Captura 149](img/c149.png)

![Captura 150](img/c150.png)

![Captura 151](img/c151.png)

![Captura 152](img/c152.png)

![Captura 153](img/c153.png)

![Captura 154](img/c154.png)

![Captura 155](img/c155.png)

---

## ✅ Resultado

El servidor web quedó con monitoreo completo:
- Los **registros** van a CloudWatch Logs, con una métrica de errores 404 y una alarma por correo.
- Hay **métricas internas** del sistema: disco y memoria.
- Llega una **notificación** si la instancia se detiene o se termina.
- **AWS Config** audita el etiquetado y los volúmenes sin uso.

## 💡 Conceptos clave

- **Agente de CloudWatch:** recopila lo que EC2 no puede ver desde fuera de la instancia (memoria, disco, archivos de log). Su configuración puede vivir en Parameter Store.
- **Run Command:** ejecuta tareas administrativas en las instancias sin SSH.
- **Filtros de métricas:** convierten patrones de los registros en números que se pueden graficar y alarmar.
- **Alarmas:** tienen tres estados, OK, ALARM y *Datos insuficientes*, y pueden notificar por SNS.
- **EventBridge:** reacciona a eventos en casi tiempo real, como los cambios de estado de EC2, y los envía a destinos como SNS o Lambda.
- **AWS Config:** registra la configuración de los recursos y la evalúa contra reglas de cumplimiento.

## 🔗 Recursos

- [Agente de CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html)
- [Sintaxis de patrones de filtro](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/FilterAndPatternSyntax.html)
- [Eventos de cambio de estado de EC2 en EventBridge](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-instance-state-changes.html)
- [Reglas administradas de AWS Config](https://docs.aws.amazon.com/config/latest/developerguide/managed-rules-by-aws-config.html)

---

⬅️ [Lab 185 · Trabajo con Amazon S3](../../15-modulo-almacenamiento-y-archivado/04-lab-185-trabajo-con-amazon-s3/) · [Índice](../../README.md) · [Lab 187 · Trabajo con AWS CloudTrail](../02-lab-187-trabajo-con-aws-cloudtrail/) ➡️
