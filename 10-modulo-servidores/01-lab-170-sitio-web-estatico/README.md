# Lab 170 · Creación de un sitio web estático en Amazon S3

> **AWS re/Start · Generation Chile** — Módulo 10 · Servidores

| | |
|---|---|
| **Servicios** | Amazon S3, AWS IAM, Amazon EC2, AWS Systems Manager (Session Manager) |
| **Herramientas** | AWS CLI, editor `vi`, script Bash |
| **Región** | us-west-2 (Oregón) |
| **Bucket** | `mhuaiquil256` |

## 🎯 Objetivo

Publicar el sitio web de una cafetería en un bucket de Amazon S3 usando solo la **AWS CLI** desde una instancia EC2, y crear un script que permita volver a publicar el sitio cada vez que cambien sus archivos.

**Temas tratados**

- Ejecutar comandos de la AWS CLI para IAM y Amazon S3
- Implementar un sitio web estático en un bucket de S3
- Crear un script que copie archivos locales a Amazon S3

## 🏗️ Arquitectura

El navegador del cliente accede directamente al punto de enlace de sitio web del bucket de S3. No hay servidores web que administrar.

![Diagrama de arquitectura](img/c1.png)

---

## 🛠️ Desarrollo

### Tarea 1: Conectarse a la instancia EC2 con Session Manager

1. En el panel **Details** del laboratorio copié la URL `InstanceSessionUrl` y la abrí en el navegador. Se abrió una terminal en la instancia, sin necesidad de llaves SSH.

   ![InstanceSessionUrl](img/c2.png)

   ![Terminal de Session Manager](img/c3.png)

2. Cambié al usuario `ec2-user` y comprobé el directorio:

   ```bash
   sudo su -l ec2-user
   pwd
   ```

   ![Cambiar a ec2-user](img/c4.png)

   ![Directorio /home/ec2-user](img/c5.png)

### Tarea 2: Configurar la AWS CLI

Amazon Linux ya trae la AWS CLI instalada; solo faltaba darle credenciales.

```bash
aws configure
```

| Pregunta | Valor |
|---|---|
| AWS Access Key ID | La `AccessKey` del panel del laboratorio |
| AWS Secret Access Key | La `SecretKey` del panel del laboratorio |
| Default region name | `us-west-2` |
| Default output format | `json` |

![aws configure](img/c6.png)

![Credenciales configuradas (claves ocultas)](img/c7.png)

> Las claves de acceso se ocultaron en la captura. Nunca se deben publicar, aunque sean de un entorno de práctica.

### Tarea 3: Crear un bucket de S3 con la AWS CLI

```bash
aws s3api create-bucket --bucket mhuaiquil256 --region us-west-2 --create-bucket-configuration LocationConstraint=us-west-2
```

La respuesta en JSON confirma la ubicación del bucket nuevo.

![Bucket creado](img/c8.png)

> El nombre de un bucket debe ser **único en todo el mundo**, por eso se combina una inicial, el apellido y números.

### Tarea 4: Crear un usuario de IAM con acceso completo a S3

1. Creé el usuario `awsS3user` y su contraseña de acceso a la consola:

   ```bash
   aws iam create-user --user-name awsS3user
   aws iam create-login-profile --user-name awsS3user --password Training123!
   ```

   ![create-user](img/c9.png)

   ![create-login-profile](img/c10.png)

2. Copié el ID de cuenta (12 dígitos), cerré sesión e ingresé a la consola como **usuario de IAM** `awsS3user`.

   ![ID de cuenta](img/c11.png)

   ![Inicio de sesión como usuario de IAM](img/c12.png)

   ![Credenciales de awsS3user](img/c13.png)

3. Al abrir S3, el usuario todavía **no tenía permisos** para listar los buckets.

   ![Buscar S3](img/c14.png)

   ![Menú de S3](img/c15.png)

   ![Error de permisos](img/c16.png)

4. Desde la terminal busqué las políticas administradas que contienen "S3" y encontré **`AmazonS3FullAccess`**:

   ```bash
   aws iam list-policies --query "Policies[?contains(PolicyName,'S3')]"
   ```

   ![Políticas con S3](img/c17.png)

5. Asigné esa política al usuario:

   ```bash
   aws iam attach-user-policy --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess --user-name awsS3user
   ```

   ![attach-user-policy](img/c18.png)

6. Al actualizar la consola, el bucket ya aparecía.

   ![Bucket visible](img/c19.png)

   ![Lista de buckets](img/c20.png)

### Tarea 5: Ajustar los permisos del bucket

Para que cualquier persona pueda ver el sitio, el bucket debe permitir acceso público.

1. En **Permisos → Bloquear acceso público** elegí **Editar**, desmarqué **Bloquear todo el acceso público**, guardé y escribí `confirmar`.

   ![Pestaña Permisos](img/c21.png)

   ![Desmarcar bloqueo público](img/c22.png)

   ![Guardar cambios](img/c23.png)

   ![Confirmar](img/c24.png)

   ![Bloqueo público desactivado](img/c25.png)

2. En **Propiedad de objetos** elegí **Editar**, seleccioné **ACL habilitadas**, acepté el aviso y guardé.

   ![Propiedad de objetos](img/c26.png)

   ![ACL habilitadas](img/c27.png)

   ![Propiedad editada](img/c28.png)

   > Las **ACL** permiten dar permisos objeto por objeto. Se necesitan aquí porque los archivos se suben con `--acl public-read`.

### Tarea 6: Extraer los archivos del sitio

```bash
cd ~/sysops-activity-files
tar xvzf static-website-v2.tar.gz
cd static-website
ls
```

El sitio tiene un `index.html` y las carpetas `css` e `images`.

![Extraer archivos](img/c29.png)

![Contenido del sitio](img/c30.png)

### Tarea 7: Subir el sitio a S3 con la AWS CLI

1. Configuré el bucket como sitio web, con `index.html` como página de inicio:

   ```bash
   aws s3 website s3://mhuaiquil256/ --index-document index.html
   ```

   ![aws s3 website](img/c31.png)

2. Subí todos los archivos con lectura pública y verifiqué el resultado:

   ```bash
   aws s3 cp /home/ec2-user/sysops-activity-files/static-website/ s3://mhuaiquil256/ --recursive --acl public-read
   aws s3 ls mhuaiquil256
   ```

   ![aws s3 cp](img/c32.png)

   ![aws s3 ls](img/c33.png)

   - `--recursive` sube todo el contenido de la carpeta, incluidas las subcarpetas.
   - `--acl public-read` deja cada archivo con permiso de lectura pública.

3. En **Propiedades** del bucket, **Alojamiento de sitios web estáticos** quedó **Habilitado** y apareció el **punto de enlace del sitio web**.

   ![Propiedades](img/c34.png)

   ![Alojamiento habilitado](img/c35.png)

   ![Punto de enlace](img/c36.png)

4. Al abrir el punto de enlace se cargó el sitio de la cafetería.

   ![Sitio publicado](img/c37.png)

### Tarea 8: Crear un script para actualizar el sitio

1. Con `history` busqué el comando `aws s3 cp` que había usado.

   ![history](img/c38.png)

2. Creé el script `update-website.sh` con `vi`:

   ```bash
   cd ~
   touch update-website.sh
   vi update-website.sh
   ```

   ![Crear el archivo](img/c39.png)

   ![Abrir con vi](img/c40.png)

   ![Modo inserción](img/c41.png)

   Contenido del script:

   ```bash
   #!/bin/bash
   aws s3 cp /home/ec2-user/sysops-activity-files/static-website/ s3://mhuaiquil256/ --recursive --acl public-read
   ```

   ![Contenido del script](img/c42.png)

   ![Script en vi](img/c43.png)

   ![Guardar con :wq](img/c44.png)

3. Le di permiso de ejecución:

   ```bash
   chmod +x update-website.sh
   ```

   ![chmod +x](img/c45.png)

4. Edité `index.html` para cambiar los colores de fondo: `aquamarine` → `gainsboro` (dos veces) y `orange` → `cornsilk`.

   ```bash
   vi sysops-activity-files/static-website/index.html
   ```

   ![Abrir index.html](img/c46.png)

   ![Colores cambiados](img/c47.png)

   ![Guardar](img/c48.png)

5. Ejecuté el script. Subió **todos** los archivos otra vez, y el sitio mostró los colores nuevos.

   ```bash
   ./update-website.sh
   ```

   ![Ejecutar el script](img/c49.png)

   ![Sitio con colores nuevos](img/c50.png)

### Desafío opcional: usar `aws s3 sync`

El script con `aws s3 cp` sube todos los archivos cada vez, aunque solo uno haya cambiado. El desafío era reemplazarlo por `aws s3 sync`.

1. Hice un cambio visible en `index.html`: el texto de las tartas pasó a decir *"Our cakes Marce are always a customer favorite!"*.

   ![Abrir index.html](img/c51.png)

   ![Texto modificado](img/c52.png)

2. Cambié el script para usar `sync`:

   ```bash
   #!/bin/bash
   aws s3 sync /home/ec2-user/sysops-activity-files/static-website/ s3://mhuaiquil256/ --acl public-read
   ```

   ![Editar el script](img/c53.png)

   ![Script con sync](img/c54.png)

3. Al ejecutarlo, **solo se subió `index.html`**, el único archivo que había cambiado.

   ![Ejecutar](img/c55.png)

   ![Solo se subió index.html](img/c56.png)

   ![Sitio con el texto nuevo](img/c57.png)

**Respuesta:** `aws s3 sync` es más eficiente porque compara los archivos locales con los del bucket y sube solo los nuevos o modificados. `aws s3 cp --recursive` sube todo siempre.

---

## ✅ Resultado

Publiqué un sitio web estático en Amazon S3 usando solo la AWS CLI, creé un usuario de IAM con permisos sobre S3 y automaticé la actualización del sitio con un script que, después del desafío, sube únicamente los archivos modificados.

## 💡 Conceptos clave

- **S3 como hosting:** un bucket puede servir un sitio web estático (HTML, CSS, imágenes) sin servidores.
- **Acceso público en capas:** para publicar hay que desactivar el bloqueo de acceso público del bucket **y** dar lectura pública a los objetos (aquí, mediante ACL).
- **Principio de privilegio mínimo:** un usuario de IAM nuevo no tiene permisos hasta que se le asigna una política.
- **`cp` vs. `sync`:** `sync` solo transfiere diferencias, lo que ahorra tiempo y solicitudes.
- **Credenciales:** las claves de acceso nunca deben quedar visibles en capturas, código ni repositorios.

## 🔗 Recursos

- [Alojamiento de sitios web estáticos en Amazon S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html)
- [Referencia de `aws s3 sync`](https://docs.aws.amazon.com/cli/latest/reference/s3/sync.html)
- [Referencia de `aws s3api`](https://docs.aws.amazon.com/cli/latest/reference/s3api/)
- [Solución de problemas de la AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-troubleshooting.html)

---

⬅️ [Lab 169 · Uso de AWS Systems Manager](../../09-modulo-herramientas-de-automatizacion/01-lab-169-aws-systems-manager/) · [Índice](../../README.md) · [Lab 171 · Creación de instancias EC2](../02-lab-171-creacion-de-instancias-ec2/) ➡️
