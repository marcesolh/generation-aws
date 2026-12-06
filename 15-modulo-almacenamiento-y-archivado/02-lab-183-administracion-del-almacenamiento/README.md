# Lab 183 · Administración del almacenamiento

> **AWS re/Start · Generation Chile** — Módulo 15 · Almacenamiento y archivado

| | |
|---|---|
| **Servicios** | Amazon EBS (instantáneas), Amazon EC2, Amazon S3 (control de versiones), AWS IAM (perfil de instancia) |
| **Herramientas** | AWS CLI, `cron`, Python (boto3), `aws s3 sync` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Automatizar tareas de almacenamiento desde la línea de comandos:
- crear instantáneas de EBS de forma manual y **programada con cron**;
- conservar solo las **dos más recientes** con un script en Python;
- en el desafío, **sincronizar** archivos con S3 y recuperar un archivo borrado usando el **control de versiones**.

## 🏗️ Arquitectura

**Command Host** ejecuta los comandos. **Processor** es la instancia cuyo volumen se respalda. Los archivos se sincronizan con un bucket de S3.

![Arquitectura](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Crear y configurar recursos

**1.1 Bucket de S3:** creé el bucket `s3-bucket-1610` en us-west-2.

![Buscar S3](img/c1.png)

![Amazon S3](img/c2.png)

![Crear bucket s3-bucket-1610](img/c3.png)

**1.2 Perfil de instancia:** a la instancia **Processor** le asigné el rol de IAM **`S3BucketAccess`** (*Acciones → Seguridad → Modificar rol de IAM*), para que pueda usar S3 sin claves guardadas.

![Buscar EC2](img/c4.png)

![Instancias: Processor y Command Host](img/c5.png)

![Modificar rol de IAM](img/c6.png)

![S3BucketAccess](img/c7.png)

![Rol asignado](img/c8.png)

### Tarea 2: Crear instantáneas de la instancia

**2.1 Conectarse a Command Host**

![Command Host](img/c9.png)

![Terminal](img/c10.png)

**2.2 Instantánea inicial**

Obtuve los ID del volumen y de la instancia con consultas `--query`:

```bash
aws ec2 describe-instances --filter 'Name=tag:Name,Values=Processor' \
  --query 'Reservations[0].Instances[0].BlockDeviceMappings[0].Ebs.{VolumeId:VolumeId}'
aws ec2 describe-instances --filters 'Name=tag:Name,Values=Processor' \
  --query 'Reservations[0].Instances[0].InstanceId'
```

![VolumeId](img/c11.png)

![InstanceId](img/c12.png)

Para tener una instantánea **coherente**, detuve la instancia antes de crearla y la volví a iniciar al terminar:

```bash
aws ec2 stop-instances --instance-ids <INSTANCE-ID>
aws ec2 wait instance-stopped --instance-id <INSTANCE-ID>
aws ec2 create-snapshot --volume-id <VOLUME-ID>
aws ec2 wait snapshot-completed --snapshot-id <SNAPSHOT-ID>
aws ec2 start-instances --instance-ids <INSTANCE-ID>
```

![stop-instances](img/c13.png)

> `aws ec2 wait …` **no imprime nada**: solo bloquea la terminal hasta que se cumple la condición. Que no devuelva salida es lo esperado.

![wait instance-stopped (sin salida)](img/c14.png)

![create-snapshot](img/c15.png)

![wait snapshot-completed](img/c16.png)

![start-instances](img/c17.png)

**2.3 Programar instantáneas con cron**

Creé una tarea **cron** que genera una instantánea **cada minuto**:

```bash
echo "* * * * *  aws ec2 create-snapshot --volume-id <VOLUME-ID> 2>&1 >> /tmp/cronlog" > cronjob
crontab cronjob
```

![crontab](img/c18.png)

Después de unos minutos ya había varias:

```bash
aws ec2 describe-snapshots --filters "Name=volume-id,Values=<VOLUME-ID>"
```

![Varias instantáneas](img/c19.png)

![describe-snapshots](img/c20.png)

![Instantáneas completadas](img/c21.png)

**2.4 Conservar solo las dos últimas**

Detuve cron con `crontab -r` y revisé el script `snapshotter_v2.py`. El script crea una instantánea por volumen y borra las más antiguas, hasta dejar `MAX_SNAPSHOTS = 2`.

![crontab -r](img/c22.png)

![snapshotter_v2.py](img/c23.png)

> **Problema:** `python3 snapshotter_v2.py` falló con `ModuleNotFoundError: No module named 'boto3'`, porque en esa instancia boto3 estaba instalado para otra versión de Python.
>
> **Solución:** lo ejecuté con **`python3.8 snapshotter_v2.py`**. El script borró las instantáneas antiguas y quedaron solo 2.
>
> ![De 5 instantáneas a 2](img/c24.png)

### Tarea 3: 🏆 Desafío: sincronizar archivos con S3

Descargué y descomprimí los archivos de muestra (`file1.txt`, `file2.txt`, `file3.txt`), activé el **control de versiones** y sincronicé:

```bash
aws s3api put-bucket-versioning --bucket s3-bucket-1610 \
  --versioning-configuration Status=Enabled
aws s3 sync files s3://s3-bucket-1610/files/
aws s3 ls s3://s3-bucket-1610/files/
```

![Comandos del desafío](img/c25.png)

![wget files.zip](img/c26.png)

![unzip, versioning y sync](img/c27.png)

Borré `file1.txt` en local y sincronicé con **`--delete`**, que también lo elimina del bucket:

```bash
rm files/file1.txt
aws s3 sync files s3://s3-bucket-1610/files/ --delete
```

Con el control de versiones activo, el objeto **no se pierde**: S3 agrega un **marcador de eliminación** y conserva la versión anterior.

```bash
aws s3api list-object-versions --bucket s3-bucket-1610 --prefix files/file1.txt
aws s3api get-object --bucket s3-bucket-1610 --key files/file1.txt \
  --version-id <VERSION-ID> files/file1.txt
```

![Versión anterior + DeleteMarker](img/c28.png)

![get-object de la versión anterior](img/c29.png)

> Tropiezo menor: escribí `ls filesls files` y la terminal respondió *No such file or directory* para `filesls`. Aun así, la misma salida muestra que `file1.txt` ya estaba de vuelta en local.
>
> ![ls con error de tipeo](img/c30.png)

Al volver a sincronizar, `file1.txt` se subió de nuevo y el bucket quedó con los 3 archivos:

![sync](img/c31.png)

![3 archivos en S3](img/c32.png)

---

## ✅ Resultado

- Creé instantáneas de EBS de forma manual, con la instancia detenida, y de forma programada con cron.
- Apliqué una retención de 2 instantáneas con boto3.
- En el desafío, recuperé un archivo borrado gracias al control de versiones de S3.

## 💡 Conceptos clave

- **`aws ec2 wait`:** espera a que un recurso llegue a un estado. Sirve para encadenar pasos en scripts.
- **Instantáneas coherentes:** detener la instancia, o al menos vaciar los búferes de escritura, evita respaldar datos a medio escribir.
- **cron:** la expresión `* * * * *` significa cada minuto. Se lista con `crontab -l` y se borra con `crontab -r`.
- **Retención:** acumular instantáneas cuesta dinero. En producción, eso se automatiza con **Amazon Data Lifecycle Manager**.
- **`aws s3 sync --delete`** replica también los borrados. Con el **control de versiones** activo, un borrado es reversible.

## 🔗 Recursos

- [AWS CLI: create-snapshot](https://docs.aws.amazon.com/cli/latest/reference/ec2/create-snapshot.html)
- [Amazon Data Lifecycle Manager](https://docs.aws.amazon.com/ebs/latest/userguide/snapshot-lifecycle.html)
- [Control de versiones en S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)
- [AWS CLI: s3 sync](https://docs.aws.amazon.com/cli/latest/reference/s3/sync.html)

---

⬅️ [Lab 182 · Trabajo con Amazon EBS](../01-lab-182-trabajo-con-amazon-ebs/) · [Índice](../../README.md) · [Lab 184 · Desafío: Amazon S3](../03-lab-184-desafio-amazon-s3/) ➡️
