# Lab 176 · Amazon Route 53: enrutamiento por conmutación por error

> **AWS re/Start · Generation Chile** — Módulo 11 · Escalado y resolución de nombres

| | |
|---|---|
| **Servicios** | Amazon Route 53 (zona alojada, registros, comprobaciones de estado), Amazon CloudWatch (alarmas), Amazon SNS, Amazon EC2 |
| **Aplicación** | Sitio web de la cafetería sobre una pila LAMP, en dos instancias |
| **Región** | us-west-2 (Oregón) — Route 53 y sus alarmas operan de forma global (us-east-1) |

## 🎯 Objetivo

Hacer que el dominio del sitio apunte al **servidor principal** y que, si ese servidor falla, Route 53 **redirija automáticamente el tráfico al secundario**, en otra zona de disponibilidad, y avise por correo.

**Temas tratados**

- Configurar una comprobación de estado de Route 53 con alerta por correo electrónico
- Configurar el enrutamiento por conmutación por error (*failover*) en Route 53

## 🏗️ Arquitectura

Route 53 tiene dos registros para `www`. Normalmente responde con la IP de **CafeInstance1** (zona A). Si la comprobación de estado detecta que falla, responde con la de **CafeInstance2** (zona B) y CloudWatch envía una alerta por correo.

![Diagrama de arquitectura](img/arquitectura.png)

![Diagrama de conmutación por error](img/c1.png)

---

## 🛠️ Desarrollo

### Tarea 1: Confirmar los dos sitios de la cafetería

1. En **EC2 → Instancias** estaban las dos instancias creadas por CloudFormation:

   | Instancia | Zona | IP pública |
   |---|---|---|
   | CafeInstance1 (principal) | us-west-2a | 52.27.179.214 |
   | CafeInstance2 (secundaria) | us-west-2b | 34.211.119.32 |

   ![Buscar EC2](img/c2.png)

   ![Instancias](img/c3.png)

2. Abrí las dos URL. Cada página muestra en **Server Information** su IP y su zona: us-west-2a y us-west-2b.

   ![Sitio principal (us-west-2a)](img/c4.png)

   ![Sitio secundario (us-west-2b)](img/c5.png)

3. Hice un pedido de prueba para confirmar que la aplicación funcionaba.

   ![Menú](img/c6.png)

   ![Pedido](img/c7.png)

   ![Confirmación del pedido](img/c8.png)

### Tarea 2: Crear la comprobación de estado

1. En **Route 53 → Comprobaciones de estado → Crear comprobación de estado**:

   | Opción | Valor |
   |---|---|
   | Nombre | `Primary-Website-Health` |
   | Qué monitorear | Punto de enlace, por **dirección IP** |
   | Dirección IP / ruta | `52.27.179.214` / `cafe` |
   | Intervalo de solicitud | **Rápido (10 segundos)** |
   | Umbral de error | **2** |

   > El panel de Route 53 muestra algunos errores de permisos por las restricciones de la cuenta de laboratorio; no afectan la actividad.

   ![Buscar Route 53](img/c9.png)

   ![Panel de Route 53](img/c10.png)

   ![Comprobaciones de estado](img/c11.png)

   ![Configuración](img/c12.png)

   ![Configuración avanzada: 10 s y umbral 2](img/c13.png)

   ![Crear comprobación](img/c14.png)

   ![Comprobación creada](img/c15.png)

2. Creé la alarma desde la pestaña **Alarmas** de la comprobación (**Crear una alarma de CloudWatch**). Ajusté el **período a 1 minuto** y la condición a **`HealthCheckStatus` menor que 1** (es decir, cuando deja de estar sana).

   ![Pestaña Alarmas](img/c16.png)

   ![Métrica HealthCheckStatus](img/c17.png)

   ![Período de 1 minuto](img/c18.png)

   ![Condición: menor que 1](img/c19.png)

3. En **Notificación** elegí **Crear un tema nuevo** de SNS, `Primary-Website-Health`, con mi correo como destino.

   ![Configurar acciones](img/c20.png)

   ![En modo alarma](img/c21.png)

   ![Nuevo tema SNS (correo oculto)](img/c22.png)

   ![Resto de acciones](img/c24.png)

4. Confirmé la suscripción desde el correo que envió AWS.

   ![Correo de confirmación](img/c23.png)

   ![Suscripción confirmada](img/c25.png)

5. Nombré la alarma `Primary-Website-Health-alarm`, revisé y la creé. Quedó en estado **Correcto**.

   ![Nombre y descripción](img/c26.png)

   ![Vista previa](img/c27.png)

   ![Condiciones](img/c28.png)

   ![Crear alarma](img/c29.png)

   ![Alarma creada](img/c30.png)

   ![Alarma en Correcto](img/c31.png)

   ![Ajuste del rango del gráfico](img/c32.png)

### Tarea 3: Crear los registros de conmutación por error

1. En **Zonas alojadas** abrí el dominio del laboratorio (`4083775_1791844070.vocareum.training`). Al principio solo tenía los registros **NS** y **SOA**.

   ![Buscar Route 53](img/c33.png)

   ![Panel](img/c34.png)

   ![Zonas alojadas](img/c35.png)

   ![Registros NS y SOA](img/c36.png)

2. **Registro principal:**

   | Opción | Valor |
   |---|---|
   | Nombre | `www` |
   | Tipo | A |
   | Valor | `52.27.179.214` (CafeInstance1) |
   | TTL | 15 segundos |
   | Política | Conmutación por error → **Principal** |
   | Comprobación de estado | `Primary-Website-Health` |
   | ID de registro | `FailoverPrimary` |

   ![Crear registro principal](img/c37.png)

   ![Principal con comprobación de estado](img/c38.png)

   ![Registro creado](img/c39.png)

3. **Registro secundario:**

   | Opción | Valor |
   |---|---|
   | Nombre | `www` |
   | Tipo | A |
   | Valor | `34.211.119.32` (CafeInstance2) |
   | TTL | 15 segundos |
   | Política | Conmutación por error → **Secundario** |
   | Comprobación de estado | *(ninguna)* |
   | ID de registro | `FailoverSecondary` |

   ![Crear registro secundario](img/c40.png)

   ![Secundario](img/c41.png)

   ![Cuatro registros](img/c42.png)

> **TTL de 15 segundos:** los clientes guardan la respuesta DNS muy poco tiempo, así que el cambio al servidor secundario se nota rápido.

### Tarea 4: Verificar la resolución DNS

Abrí `http://www.4083775_1791844070.vocareum.training/cafe`. Cargó el sitio desde **CafeInstance1 (us-west-2a)**.

![Nombre del registro](img/c43.png)

![Sitio servido por la instancia principal](img/c44.png)

### Tarea 5: Probar la conmutación por error

1. Simulé una falla **deteniendo CafeInstance1**.

   ![Buscar EC2](img/c45.png)

   ![Detener instancia](img/c46.png)

   ![Confirmar](img/c47.png)

   ![CafeInstance1 deteniéndose](img/c48.png)

2. En Route 53, la comprobación `Primary-Website-Health` pasó a **Mal estado** y la alarma, a **En alarma**.

   ![Buscar Route 53](img/c49.png)

   ![Panel](img/c50.png)

   ![Comprobación en mal estado](img/c51.png)

   ![Detalle de la comprobación](img/c54.png)

3. Llegó el correo **ALARM: "Primary-Website-Health-alarm"** con el detalle del cambio de estado.

   ![Correo de alarma](img/c52.png)

4. La IP directa de CafeInstance1 ya no respondía, pero **el dominio siguió funcionando**: al recargarlo, *Server Information* mostraba **us-west-2b** y la IP de CafeInstance2.

   ![IP de la instancia principal sin respuesta](img/c53.png)

   ![El dominio ahora sirve desde us-west-2b](img/c55.png)

---

## ✅ Resultado

Configuré una comprobación de estado con alerta por correo y dos registros DNS de conmutación por error. Al detener el servidor principal, Route 53 dirigió automáticamente el dominio al servidor secundario, en otra zona de disponibilidad, sin cambiar la URL que usan los clientes.

## 💡 Conceptos clave

- **Comprobación de estado de Route 53:** solicita periódicamente una URL y marca el punto de enlace como sano o no sano.
- **Enrutamiento por conmutación por error:** dos registros con el mismo nombre; el **principal** se usa mientras su comprobación esté sana, y si no, se responde con el **secundario**.
- **TTL bajo:** acelera la conmutación porque los clientes vuelven a consultar el DNS pronto.
- **CloudWatch + SNS:** la métrica `HealthCheckStatus` dispara una alarma que notifica por correo; la suscripción debe confirmarse.
- **Alta disponibilidad entre zonas:** tener la aplicación duplicada en otra zona permite seguir operando si una falla.

## 🔗 Recursos

- [Comprobaciones de estado de Amazon Route 53](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html)
- [Enrutamiento por conmutación por error](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-failover.html)
- [Supervisar comprobaciones de estado con CloudWatch](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/monitoring-health-checks.html)

---

⬅️ [Lab 175 · Escalado automático](../02-lab-175-escalado-automatico/) · [Índice](../../README.md)
