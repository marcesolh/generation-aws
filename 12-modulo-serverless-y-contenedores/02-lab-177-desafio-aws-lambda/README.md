# Lab 177 · Desafío: ejercicio de AWS Lambda

> **AWS re/Start · Generation Chile** — Módulo 12 · Serverless y contenedores

| | |
|---|---|
| **Servicios** | AWS Lambda, Amazon S3, Amazon SNS, AWS IAM |
| **Lenguaje** | Python (boto3) |
| **Herramientas** | Consola de AWS, editor de código de Lambda |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Crear una función Lambda que **cuente las palabras** de cualquier archivo de texto que se suba a un bucket de S3 y envíe el resultado por **correo electrónico** mediante SNS.

El mensaje debe tener este formato y el asunto **Word Count Result**:

```
The word count in the <nombre del archivo> file is <n>.
```

## 🏗️ Arquitectura

1. Subo un archivo `.txt` al bucket de S3.
2. El evento de creación del objeto invoca a la función Lambda `WordCountFunction`.
3. La función lee el archivo, cuenta sus palabras y publica el resultado en el tema de SNS `WordCountTopic`.
4. SNS envía el correo.

```
S3 (archivo .txt) ──evento──▶ Lambda WordCountFunction ──publish──▶ SNS WordCountTopic ──▶ correo
```

---

## 🛠️ Desarrollo

### 1. Tema de SNS y suscripción por correo

Creé el tema estándar **`WordCountTopic`** y lo suscribí a mi correo (aquí ocultado) con el protocolo *Correo electrónico*. Luego confirmé la suscripción desde el mensaje de AWS.

![Buscar SNS](img/c1.png)

![Temas (0)](img/c2.png)

![Crear tema estándar WordCountTopic](img/c3.png)

![Crear tema](img/c4.png)

![Tema creado](img/c5.png)

![Crear suscripción por correo (correo oculto)](img/c6.png)

![Suscripción pendiente de confirmación](img/c7.png)

![Correo de confirmación](img/c8.png)

![Suscripción confirmada](img/c9.png)

### 2. Función Lambda `WordCountFunction`

Creé la función desde cero, con un tiempo de ejecución de Python y el rol existente **`LambdaAccessRole`**, que ya trae los permisos para leer de S3, publicar en SNS y escribir logs.

![Buscar Lambda](img/c10.png)

![Lambda](img/c11.png)

![Crear desde cero](img/c12.png)

![Configuración adicional](img/c13.png)

![Rol de ejecución: LambdaAccessRole](img/c14.png)

![Rol seleccionado](img/c15.png)

![Función creada](img/c16.png)

### 3. Código

Reemplacé el código por defecto con el mío y lo desplegué con **Deploy**.

```python
import json
import urllib.parse
import boto3

s3 = boto3.client('s3')
sns = boto3.client('sns')

# ARN del tema SNS creado en el paso 1
SNS_TOPIC_ARN = 'arn:aws:sns:us-west-2:<ID de cuenta>:WordCountTopic'

def lambda_handler(event, context):
    # Si se prueba desde la consola sin un evento de S3, no falla
    if 'Records' not in event:
        print("Evento de prueba manual detectado (sin registros de S3).")
        return {
            'statusCode': 200,
            'body': json.dumps("Prueba manual exitosa. Sube un archivo a S3 para la prueba real.")
        }

    # Bucket y nombre del archivo que disparó el evento
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = urllib.parse.unquote_plus(event['Records'][0]['s3']['object']['key'], encoding='utf-8')

    try:
        response = s3.get_object(Bucket=bucket, Key=key)
        file_content = response['Body'].read().decode('utf-8')

        word_count = len(file_content.split())
        message = f"The word count in the {key} file is {word_count}."

        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject='Word Count Result',
            Message=message
        )
        return {'statusCode': 200, 'body': json.dumps(message)}

    except Exception as e:
        print(f"Error procesando el archivo {key}: {str(e)}")
        raise e
```

Algunas decisiones:

- **`unquote_plus`**: S3 codifica los espacios y caracteres especiales del nombre del archivo en el evento (por ejemplo, `mi archivo.txt` llega como `mi+archivo.txt`).
- **`split()`** sin argumentos separa por cualquier espacio en blanco (espacios, tabulaciones o saltos de línea) e ignora los espacios repetidos.
- **Comprobar `Records`**: así la función no falla si la pruebo con un evento vacío desde la consola.

![Código por defecto](img/c17.png)

![Código propio](img/c18.png)

![Publicación en SNS y manejo de errores](img/c19.png)

![Deploy](img/c20.png)

### 4. Tiempo de espera

El valor por defecto es 3 segundos. Lo subí a **30 segundos** para dar margen a la lectura del archivo y a la publicación en SNS.

![Configuración general: 3 s](img/c21.png)

![Tiempo de espera: 30 s](img/c22.png)

![Guardar](img/c23.png)

![Configuración actualizada](img/c24.png)

### 5. Bucket de S3 y desencadenador

Creé el bucket **`wordcount-bucket-marcela-2026`** y lo agregué como desencadenador de la función, con el evento **Todos los eventos de creación de objetos**.

![Agregar desencadenador](img/c25.png)

![Origen: S3](img/c26.png)

![Buckets (0)](img/c27.png)

![Crear bucket](img/c28.png)

![Opciones del bucket](img/c29.png)

![Bucket creado](img/c30.png)

![Configurar el desencadenador](img/c31.png)

![Bucket y tipo de evento](img/c32.png)

![Desencadenador S3 agregado](img/c33.png)

> Lambda avisa de la **invocación recursiva**: si la función escribiera en el mismo bucket que la dispara, se invocaría a sí misma sin fin. Aquí la función solo lee del bucket, así que no hay riesgo.

### 6. Prueba: subir un archivo

Subí `prueba.txt` (44 bytes) al bucket.

![Buckets](img/c34.png)

![Objetos (0)](img/c35.png)

![Cargar prueba.txt](img/c36.png)

![Carga correcta](img/c37.png)

En unos segundos llegó el correo **Word Count Result** con el texto *The word count in the prueba.txt file is 8.*

![Correo con el resultado](img/c38.png)

---

## ✅ Resultado

Cumplí el desafío: al subir un archivo de texto al bucket, la función Lambda se ejecuta sola, cuenta las palabras y el resultado llega por correo con el asunto y el formato pedidos.

## 💡 Conceptos clave

- **Arquitectura orientada a eventos:** S3 invoca a Lambda cuando se crea un objeto, sin servidores ni procesos en espera.
- **Estructura del evento de S3:** el bucket y la clave del objeto vienen en `event['Records'][0]['s3']`.
- **SNS como canal de notificación:** desacopla la función del destinatario; podría agregar más suscriptores sin cambiar el código.
- **Rol de ejecución:** define qué puede hacer la función (leer S3, publicar en SNS, escribir logs).
- **Invocación recursiva:** no se debe escribir en el mismo bucket que dispara la función.

## 🔗 Recursos

- [Usar AWS Lambda con Amazon S3](https://docs.aws.amazon.com/lambda/latest/dg/with-s3.html)
- [Tutorial: usar un desencadenador de S3 para invocar una función Lambda](https://docs.aws.amazon.com/lambda/latest/dg/with-s3-example.html)
- [Publicar mensajes en Amazon SNS](https://docs.aws.amazon.com/sns/latest/dg/sns-publishing.html)
- [Boto3: SNS.Client.publish](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/sns/client/publish.html)

---

⬅️ [Lab 178 · Trabajo con AWS Lambda](../01-lab-178-trabajo-con-aws-lambda/) · [Índice](../../README.md) · [Lab 179 · Migración a Amazon RDS](../../13-modulo-servicios-de-bases-de-datos/01-lab-179-migracion-a-amazon-rds/) ➡️
