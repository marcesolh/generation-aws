# Lab 184 · Desafío: ejercicio sobre Amazon S3

> **AWS re/Start · Generation Chile** — Módulo 15 · Almacenamiento y archivado

| | |
|---|---|
| **Servicios** | Amazon S3, Amazon EC2 |
| **Herramientas** | AWS CLI, consola de S3, EC2 Instance Connect |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

El desafío pedía:

1. Crear un bucket de S3.
2. Cargar objetos.
3. Intentar abrirlos desde el navegador.
4. Hacer público **el objeto, no el bucket**.
5. Abrirlo de nuevo.
6. Listar el contenido con la AWS CLI.

---

## 🛠️ Desarrollo

### 1. Conectarse a CLI Host y configurar la AWS CLI

![EC2](img/c1.png)

![CLI Host](img/c2.png)

![EC2 Instance Connect](img/c3.png)

![Terminal](img/c4.png)

![aws configure (claves ocultas)](img/c5.png)

### 2. Crear el bucket

```bash
aws s3 mb s3://cafe-marce1 --region 'us-west-2'
```

> En el primer intento copié el marcador de posición tal cual (`s3://<cafe-xxxnnn>`). Bash interpretó `<` como una redirección y respondió *No such file or directory*. Con el nombre real, el bucket se creó.

![make_bucket: cafe-marce1](img/c6.png)

### 3. Cargar objetos

Desde la consola de S3 subí dos imágenes al bucket.

![Buscar S3](img/c7.png)

![Bucket cafe-marce1](img/c8.png)

![Bucket vacío](img/c9.png)

![Cargar](img/c10.png)

![Dos imágenes](img/c11.png)

![Cargar](img/c12.png)

![Carga correcta](img/c13.png)

### 4. Abrir los objetos desde el navegador

![Propiedades del objeto (.jpg)](img/c14.png)

![Propiedades del objeto (.png)](img/c15.png)

Abrí los objetos con el botón **Abrir** de la consola.

![Imagen abierta](img/c16.png)

![Imagen abierta](img/c18.png)

> **Nota honesta:** el botón *Abrir* genera una **URL prefirmada**. Es un enlace temporal, firmado con mis credenciales: lleva los parámetros `X-Amz-Algorithm`, `X-Amz-Credential`, etc., que oculté en las capturas. Por eso las imágenes cargan **aunque el objeto siga siendo privado**. Con la **URL del objeto** (`https://cafe-marce1.s3.us-west-2.amazonaws.com/<clave>`), el navegador habría devuelto **AccessDenied**.
>
> No quedó registrado el paso de hacer público el objeto. Para completarlo habría que:
> 1. Desactivar *Bloquear acceso público* en el bucket.
> 2. Activar las ACL, en *Propiedad de objetos*.
> 3. Ejecutar *Acciones → Hacer público mediante ACL* sobre el objeto, o `aws s3api put-object-acl --acl public-read`.
> 4. Abrir la URL del objeto sin firma.

### 5. Listar el contenido con la AWS CLI

```bash
aws s3 ls s3://cafe-marce1/ --human-readable --summarize
```

![Total Objects: 2 · Total Size: 1.3 MiB](img/c17.png)

> También probé `aws s3 ls s3://cafe-marce1/images/`, que devolvió 0 objetos porque subí las imágenes a la raíz del bucket y no a una carpeta `images/`.

![Historial completo (claves ocultas)](img/c19.png)

---

## ✅ Resultado

| Requisito | Estado |
|---|---|
| Crear el bucket | ✅ `cafe-marce1` |
| Cargar objetos | ✅ 2 imágenes (1.3 MiB) |
| Abrir desde el navegador | ✅ Con URL prefirmada |
| Hacer público el objeto | ⚠️ No registrado; los pasos quedan descritos arriba |
| Listar con la CLI | ✅ `aws s3 ls --summarize` |

## 💡 Conceptos clave

- **Por defecto, S3 es privado.** El *Bloqueo de acceso público* y la configuración *Propietario del bucket obligatorio*, que desactiva las ACL, vienen activados en los buckets nuevos.
- **Hay dos formas de abrir un objeto:**
  - Con la **URL prefirmada**: es temporal y no requiere que el objeto sea público.
  - Con la **URL pública** del objeto: solo funciona si el objeto es público.
- **Hacer público un solo objeto, no el bucket**, limita lo que queda expuesto.
- **`aws s3 ls --human-readable --summarize`** muestra los tamaños legibles y el total de objetos.

## 🔗 Recursos

- [Bloquear el acceso público en S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)
- [Compartir objetos con URL prefirmadas](https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html)
- [Información general de las ACL](https://docs.aws.amazon.com/AmazonS3/latest/userguide/acl-overview.html)

---

⬅️ [Lab 183 · Administración del almacenamiento](../02-lab-183-administracion-del-almacenamiento/) · [Índice](../../README.md) · [Lab 185 · Trabajo con Amazon S3](../04-lab-185-trabajo-con-amazon-s3/) ➡️
