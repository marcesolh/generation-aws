# Lab 275 · Introducción a Amazon DynamoDB

> **AWS re/Start · Generation Chile** — Módulo 06 · Bases de datos

| | |
|---|---|
| **Servicios** | Amazon DynamoDB |
| **Tipo de base de datos** | NoSQL (clave-valor y documentos) |
| **Herramienta** | Consola de administración de AWS |
| **Región** | us-west-2 (Oregón) |

## 🎯 Objetivo

Crear una tabla en Amazon DynamoDB para guardar una pequeña biblioteca de música, agregar y modificar elementos, consultarla con **Query** y **Scan**, y finalmente eliminarla.

## 🧩 Escenario

Se necesita una base de datos flexible para registrar canciones. A diferencia de una base relacional, cada canción puede tener atributos distintos (álbum, género, duración) sin definir antes un esquema fijo.

**Temas tratados**

- Crear una tabla de Amazon DynamoDB
- Ingresar datos en la tabla
- Modificar un elemento existente
- Consultar la tabla (Query y Scan)
- Eliminar la tabla

---

## 🛠️ Desarrollo

### Tarea 1: Crear una nueva tabla

Cada tabla de DynamoDB necesita una **clave de partición** y, opcionalmente, una **clave de ordenación**. La combinación de ambas identifica de forma única cada elemento.

1. En la consola, busqué **DynamoDB** en el menú de servicios.

   ![Buscar DynamoDB](img/cap1.png)

2. En la página principal de DynamoDB, elegí **Crear tabla**.

   ![Página principal de DynamoDB](img/cap2.png)

3. Configuré la tabla:
   - **Nombre de la tabla:** `Music`
   - **Clave de partición:** `Artist` (Cadena)
   - **Clave de ordenación:** `Song` (Cadena)
   - El resto con la configuración predeterminada. Luego elegí **Crear tabla**.

   ![Configuración de la tabla Music](img/cap3.png)

4. La tabla se creó en menos de un minuto y quedó en estado **Activa**.

   ![Tabla Music creada](img/cap4.png)

### Tarea 2: Agregar datos

En DynamoDB, un **elemento** es parecido a una fila y un **atributo** es parecido a una columna. Solo la clave de partición y la de ordenación son obligatorias; el resto de los atributos puede variar entre elementos.

1. Seleccioné la tabla **Music** y en **Acciones** elegí **Explorar elementos**.

   ![Menú Acciones → Explorar elementos](img/cap5.png)

   ![Tabla vacía](img/cap6.png)

2. Elegí **Crear elemento** e ingresé `Artist = Pink Floyd` y `Song = Money`.

   ![Crear el primer elemento](img/cap7.png)

3. Con **Agregar nuevo atributo** sumé un atributo de tipo Cadena y otro de tipo Número:

   | Atributo | Tipo | Valor |
   |---|---|---|
   | `Album` | Cadena | `The Dark Side of the Moon` |
   | `Year` | Número | `1973` |

   ![Tipos de atributo disponibles](img/cap8.png)

   ![Atributos Album y Year](img/cap9.png)

4. Elegí **Crear elemento** y el elemento quedó guardado.

   ![Botón Crear elemento](img/cap10.png)

   ![Primer elemento guardado](img/cap11.png)

5. Creé un segundo elemento. Este incluye un atributo nuevo, **Genre**, que el primero no tiene: es un ejemplo de que no hace falta definir un esquema antes.

   | Artist | Song | Album | Year | Genre |
   |---|---|---|---|---|
   | John Lennon | Imagine | Imagine | 1971 | Soft rock |

   ![Segundo elemento](img/cap12.png)

   ![Dos elementos en la tabla](img/cap13.png)

6. Creé un tercer elemento con otro atributo nuevo, **LengthSeconds**:

   | Artist | Song | Album | Year | LengthSeconds |
   |---|---|---|---|---|
   | Psy | Gangnam Style | Psy 6 (Six Rules), Part 1 | 2011 | 219 |

   ![Tercer elemento](img/cap14.png)

   ![Tres elementos en la tabla](img/cap15.png)

   ![Elemento guardado correctamente](img/cap16.png)

### Tarea 3: Modificar un elemento existente

El año de la canción de Psy estaba mal: debía ser **2012**.

1. En **Explorar elementos**, seleccioné el elemento de **Psy** y elegí **Editar elemento**.

   ![Seleccionar el elemento de Psy](img/cap17.png)

2. Cambié `Year` de `2011` a `2012` y elegí **Guardar y cerrar**.

   ![Editar el año](img/cap18.png)

   ![Guardar y cerrar](img/cap19.png)

   ![Elemento actualizado](img/cap20.png)

### Tarea 4: Consultar la tabla

DynamoDB tiene dos formas de leer datos:

- **Query (Consulta):** busca por clave de partición (y opcionalmente de ordenación). Usa el índice, así que es muy rápida.
- **Scan (Examen):** recorre **todos** los elementos de la tabla. Es menos eficiente y puede tardar en tablas grandes.

1. Elegí **Consulta** e ingresé `Artist = Psy` y `Song = Gangnam Style`. Luego elegí **Ejecutar**.

   ![Consulta por clave](img/cap21.png)

   ![Resultado de la consulta](img/cap22.png)

2. Elegí **Examen** y agregué un filtro: atributo `Year`, tipo **Número**, valor `1971`.

   ![Examen con filtro por año](img/cap23.png)

3. Solo apareció la canción lanzada en 1971. El resumen muestra que se examinaron 3 elementos para devolver 1, lo que ilustra por qué Scan es menos eficiente.

   ![Resultado del examen](img/cap24.png)

### Tarea 5: Eliminar la tabla

Eliminar la tabla también borra todos sus datos.

1. En **Tablas**, seleccioné **Music** y elegí **Eliminar**.

   ![Seleccionar la tabla](img/cap25.png)

2. En el cuadro de confirmación escribí `confirmar` y elegí **Eliminar**.

   ![Cuadro de eliminación](img/cap26.png)

   ![Confirmar la eliminación](img/cap27.png)

3. La tabla pasó a estado **Eliminando** y luego desapareció de la lista.

   ![Tabla eliminándose](img/cap28.png)

   ![Sin tablas](img/cap29.png)

---

## ✅ Resultado

Creé, poblé, modifiqué, consulté y eliminé una tabla de DynamoDB desde la consola de AWS.

## 💡 Conceptos clave

- **Sin esquema fijo:** cada elemento puede tener atributos distintos. Solo las claves son obligatorias.
- **Clave primaria compuesta:** `Artist` (partición) + `Song` (ordenación) identifican cada canción de forma única.
- **Query vs. Scan:** Query usa la clave y es eficiente; Scan lee toda la tabla y luego filtra, por lo que consume más capacidad.
- **Servicio administrado:** no hay servidores que configurar; la tabla está lista en segundos.

## 🔗 Recursos

- [Documentación de Amazon DynamoDB](https://docs.aws.amazon.com/dynamodb/)

---

⬅️ [Lab 274 · Amazon Aurora](../08-lab-274-amazon-aurora/) · [Índice](../../README.md)
