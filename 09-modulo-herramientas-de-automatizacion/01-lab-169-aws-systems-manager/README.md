# Lab 169 · Uso de AWS Systems Manager

> **AWS re/Start · Generation Chile** — Módulo 09 · Herramientas de automatización

| | |
|---|---|
| **Servicios** | AWS Systems Manager (Fleet Manager, Inventario, Run Command, Parameter Store, Session Manager), Amazon EC2 |
| **Herramientas** | Consola de AWS, AWS CLI |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Administrar una instancia EC2 **sin conectarme por SSH**, usando las capacidades de **AWS Systems Manager**:

1. **Inventario:** saber qué software tiene la instancia.
2. **Run Command:** instalar una aplicación de forma remota.
3. **Parameter Store:** activar una función de la aplicación con un parámetro.
4. **Session Manager:** abrir una terminal desde el navegador.

## 🏗️ Arquitectura

**Run Command** ejecuta un documento que instala Apache, PHP, el AWS SDK para PHP y la aplicación *Widget Manufacturing Dashboard*:

![Arquitectura de Run Command](img/arquitectura-run-command.png)

---

## 🛠️ Desarrollo

### Tarea 1: Generar el inventario de la instancia administrada

En **Fleet Manager** apareció la **instancia administrada**, que ya tiene el agente de SSM instalado. Desde *Administración de cuentas → Configurar el inventario* creé la asociación **Inventory-Association** para esa instancia:

![Captura 1](img/c1.png)

![Captura 2](img/c2.png)

![Captura 3](img/c3.png)

![Captura 4](img/c4.png)

![Captura 5](img/c5.png)

![Captura 6](img/c6.png)

Al terminar, la instancia mostró su inventario: aplicaciones instaladas con su versión y editor, entre otros datos:

![Captura 7](img/c7.png)

![Captura 8](img/c8.png)

![Captura 9](img/c9.png)

### Tarea 2: Instalar una aplicación con Run Command

En **Run Command** busqué el documento propio del laboratorio (filtro *Propietario: De mi propiedad*), terminado en **`InstallDashboardApp`**. Elegí la instancia **a mano** como destino y desactivé la salida a S3:

![Captura 10](img/c10.png)

![Captura 11](img/c11.png)

![Captura 12](img/c12.png)

![Captura 13](img/c13.png)

![Captura 14](img/c14.png)

![Captura 15](img/c15.png)

![Captura 16](img/c16.png)

La consola muestra el **comando equivalente de la CLI**, útil para guardarlo en un script:

```bash
aws ssm send-command \
  --document-name "<cuenta>-InstallDashboardApp-<sufijo>" --document-version "1" \
  --targets '[{"Key":"InstanceIds","Values":["i-06f0f2c2935e02507"]}]' \
  --parameters '{}' --timeout-seconds 600 --max-concurrency "50" --max-errors "0" \
  --region us-west-2
```

![Captura 17](img/c17.png)

El estado pasó de *En curso* a **Éxito**:

![Captura 18](img/c18.png)

![Captura 19](img/c19.png)

Al abrir la IP pública del servidor apareció el **Widget Manufacturing Dashboard**. Todo se instaló **sin abrir SSH**:

![Captura 21](img/c21.png)

### Tarea 3: Activar una función con Parameter Store

Creé el parámetro **`/dashboard/show-beta-features`** (tipo *String*, valor `True`). La aplicación lo consulta y, **si existe**, muestra una tercera gráfica, *Shipping Throughput (Beta feature)*:

![Captura 22](img/c22.png)

![Captura 23](img/c23.png)

![Captura 24](img/c24.png)

![Captura 25](img/c25.png)

![Captura 26](img/c26.png)

![Captura 27](img/c27.png)

> **Nota:** en mi caso la gráfica beta ya aparecía en la captura de la tarea 2, porque en *Mis parámetros* había quedado el mismo parámetro de un intento anterior del laboratorio. Para comprobar que la función depende de verdad del parámetro, hice la parte opcional:

Al **eliminar el parámetro** y recargar la página, la tercera gráfica **desapareció**. Así funciona un *feature flag*: la función queda instalada, pero se activa o desactiva desde la configuración, sin volver a desplegar.

![Captura 28](img/c28.png)

![Captura 29](img/c29.png)

### Tarea 4: Acceder con Session Manager

![Arquitectura de Session Manager](img/arquitectura-session-manager.png)

En **Session Manager** inicié una sesión hacia la instancia administrada y obtuve una **shell en el navegador**, sin puerto 22, sin bastión y sin claves SSH:

![Captura 30](img/c30.png)

![Captura 31](img/c31.png)

![Captura 32](img/c32.png)

![Captura 33](img/c33.png)

Desde esa shell usé la AWS CLI, que toma las credenciales del **rol de la instancia**, para obtener la región desde los metadatos y describir las instancias:

```bash
ls /var/www/html
AZ=$(curl -s http://169.254.169.254/latest/meta-data/placement/availability-zone)
export AWS_DEFAULT_REGION=${AZ::-1}
aws ec2 describe-instances
```

![Captura 34](img/c34.png)

![Captura 35](img/c35.png)

![Captura 36](img/c36.png)

![Captura 37](img/c37.png)

---

## ✅ Resultado

Hice el inventario de la instancia, le instalé una aplicación web, activé y desactivé una función con un parámetro y entré a su terminal. Todo desde Systems Manager, **sin usar SSH en ningún momento**.

## 💡 Conceptos clave

- **Instancia administrada:** necesita el **agente de SSM** y un rol de IAM con permisos de Systems Manager.
- **Run Command:** ejecuta documentos de SSM en una o muchas instancias, elegidas a mano o por etiquetas.
- **Parameter Store:** guarda configuración de forma jerárquica (`/app/opcion`), en texto plano o cifrada (`SecureString`).
- **Feature flags:** permiten activar funciones de una aplicación cambiando un parámetro, sin volver a desplegarla.
- **Session Manager:** da acceso auditable sin abrir puertos de entrada ni administrar claves.

## 🔗 Recursos

- [¿Qué es AWS Systems Manager?](https://docs.aws.amazon.com/systems-manager/latest/userguide/what-is-systems-manager.html)
- [AWS Systems Manager Run Command](https://docs.aws.amazon.com/systems-manager/latest/userguide/run-command.html)
- [Parameter Store](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html)
- [Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)

---

⬅️ [Lab 168 · Instalar y configurar AWS CLI](../../08-modulo-operaciones-del-sistema/01-lab-168-instalar-y-configurar-aws-cli/) · [Índice](../../README.md) · [Lab 170 · Creación de un sitio web estático](../../10-modulo-servidores/01-lab-170-sitio-web-estatico/) ➡️
