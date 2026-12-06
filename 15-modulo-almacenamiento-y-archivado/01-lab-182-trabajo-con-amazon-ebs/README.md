# Lab 182 · Trabajo con Amazon EBS

> **AWS re/Start · Generation Chile** — Módulo 15 · Almacenamiento y archivado

| | |
|---|---|
| **Servicios** | Amazon EBS (volúmenes e instantáneas), Amazon EC2 |
| **Herramientas** | Consola de AWS, EC2 Instance Connect, `mkfs`, `mount`, `/etc/fstab` |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Hacer el ciclo completo de un volumen de Amazon EBS:
- crearlo, asociarlo a una instancia, darle formato y montarlo;
- guardar un archivo en él y respaldarlo con una **instantánea**;
- **restaurar** un volumen nuevo desde esa instantánea.

## 🏗️ Arquitectura

![Instancia EC2 → Volumen EBS → Instantánea](img/arquitectura.png)

---

## 🛠️ Desarrollo

### Tarea 1: Crear un volumen de EBS

La instancia **Lab** está en **us-west-2a**. Los volúmenes EBS solo se pueden asociar a instancias de **la misma zona de disponibilidad**, así que creé el volumen ahí:

| Opción | Valor |
|---|---|
| Tipo | SSD de uso general (gp2) |
| Tamaño | 1 GiB |
| Zona de disponibilidad | us-west-2a |
| Etiqueta | `Name = My Volume` |

![Buscar EC2](img/c1.png)

![Instancia Lab en us-west-2a](img/c2.png)

![Elastic Block Store → Volúmenes](img/c3.png)

![Volumen raíz de 8 GiB](img/c4.png)

![Crear volumen](img/c5.png)

![gp2, 1 GiB, us-west-2a](img/c6.png)

![Etiqueta My Volume](img/c7.png)

![Volumen creado](img/c8.png)

![My Volume disponible](img/c9.png)

### Tarea 2: Asociar el volumen a la instancia

**Acciones → Asociar volumen**, elegí la instancia Lab y el dispositivo `/dev/sdf`.

![Acciones → Asociar volumen](img/c10.png)

![Instancia Lab, /dev/sdf](img/c11.png)

![Volumen en uso](img/c12.png)

### Tarea 3: Conectarse a la instancia

![EC2](img/c13.png)

![Instancia Lab](img/c14.png)

![EC2 Instance Connect](img/c15.png)

![Terminal](img/c16.png)

### Tarea 4: Crear y configurar el sistema de archivos

Antes del cambio, `df -h` mostraba solo el disco raíz:

![df -h inicial](img/c17.png)

Después di formato, monté el volumen y agregué la línea a `/etc/fstab`, para que se monte solo al reiniciar:

```bash
sudo mkfs -t ext3 /dev/sdf
sudo mkdir /mnt/data-store
sudo mount /dev/sdf /mnt/data-store
echo "/dev/sdf   /mnt/data-store ext3 defaults,noatime 1 2" | sudo tee -a /etc/fstab
```

![mkfs ext3](img/c18.png)

![mkdir](img/c19.png)

![mount + fstab](img/c20.png)

![Línea agregada a fstab](img/c20b.png)

Ahora `df -h` muestra el volumen nuevo montado en `/mnt/data-store`.

> En instancias Nitro, el dispositivo `/dev/sdf` aparece con el nombre NVMe **`/dev/nvme1n1`**. El nombre cambia, pero se trata del mismo disco.

![Volumen montado (975M)](img/c21.png)

Escribí un archivo de prueba:

```bash
sudo sh -c "echo some text has been written > /mnt/data-store/file.txt"
cat /mnt/data-store/file.txt
```

![Escribir archivo](img/c22.png)

![Contenido del archivo](img/c23.png)

### Tarea 5: Crear una instantánea

Desde **Acciones → Crear instantánea** en `My Volume`, creé la instantánea **`My Snapshot`**. Quedó en estado *Completado*, con 53 MiB, porque las instantáneas son **incrementales** y solo guardan los bloques usados.

![EC2](img/c24.png)

![Volúmenes](img/c25.png)

![My Volume](img/c26.png)

![Acciones → Crear instantánea](img/c27.png)

![My Snapshot](img/c28.png)

![Instantánea creada](img/c29.png)

![Instantáneas](img/c30.png)

![Completada: 53 MiB](img/c31.png)

Luego borré el archivo para simular una pérdida de datos:

```bash
sudo rm /mnt/data-store/file.txt
ls /mnt/data-store/file.txt   # No such file or directory
```

![rm](img/c32.png)

![El archivo ya no existe](img/c33.png)

### Tarea 6: Restaurar la instantánea

**6.1 Crear un volumen a partir de la instantánea:** usé **Acciones → Crear volumen a partir de una instantánea**, en us-west-2a, con la etiqueta `Restored Volume`.

> En el formulario apareció un aviso rojo de permisos (`ec2:DescribeFastSnapshotRestores`). La cuenta del laboratorio no puede consultar esa función opcional, pero eso **no impidió** crear el volumen.

![Crear volumen a partir de la instantánea](img/c34.png)

![Menú de la instantánea](img/c34b.png)

![Crear volumen (aviso de permisos)](img/c35.png)

![Etiqueta Restored Volume](img/c36.png)

![Volumen creado](img/c37.png)

**6.2 Asociarlo a la instancia como `/dev/sdg`:**

![Tres volúmenes](img/c38.png)

![Restored Volume disponible](img/c39.png)

![Asociar volumen](img/c40.png)

![/dev/sdg](img/c41.png)

![Asociado](img/c42.png)

**6.3 Montarlo y comprobar:**

```bash
sudo mkdir /mnt/data-store2
sudo mount /dev/sdg /mnt/data-store2
ls /mnt/data-store2/file.txt
```

![mkdir](img/c43.png)

![mount](img/c44.png)

![✅ file.txt recuperado](img/c45.png)

---

## ✅ Resultado

`file.txt` aparece en el volumen restaurado. La instantánea guardó el estado del disco **antes** del borrado, así que pude recuperar el dato aunque se había eliminado del volumen original.

## 💡 Conceptos clave

- **EBS es almacenamiento en bloques** que persiste aunque la instancia se detenga. El volumen y la instancia deben estar en la misma zona de disponibilidad.
- **Un volumen nuevo viene sin formato:** hay que crearle un sistema de archivos (`mkfs`) y montarlo. Para que el montaje sobreviva a un reinicio, se agrega a `/etc/fstab`.
- **Las instantáneas** se guardan en S3 (administrado por AWS), son incrementales y permiten crear volúmenes nuevos, incluso en otra zona de disponibilidad.
- **Nombres de dispositivo:** en instancias Nitro, `/dev/sdX` se presenta como `/dev/nvmeXn1`.

## 🔗 Recursos

- [Volúmenes de Amazon EBS](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volumes.html)
- [Hacer que un volumen esté disponible para su uso en Linux](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-using-volumes.html)
- [Instantáneas de Amazon EBS](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html)

---

⬅️ [Lab 181 · Solución de problemas de una VPC](../../14-modulo-servicios-de-redes/02-lab-181-solucion-de-problemas-de-una-vpc/) · [Índice](../../README.md) · [Lab 183 · Administración del almacenamiento](../02-lab-183-administracion-del-almacenamiento/) ➡️
