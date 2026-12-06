#!/usr/bin/env python3
"""
Regenera el índice del README principal a partir del catálogo de laboratorios.

Un laboratorio se marca como ✅ documentado cuando existe su carpeta con un README.md.
Si no existe, aparece como ⏳ pendiente.

Uso (desde la raíz del repositorio):
    python scripts/generar_indice.py
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INICIO = "<!-- INDICE:INICIO -->"
FIN = "<!-- INDICE:FIN -->"

# (carpeta del módulo, título del módulo, [(carpeta del lab, número, título), ...])
CATALOGO = [
    ("01-modulo-fundamentos-de-la-nube", "Fundamentos de la nube", [
        ("01-lab-11-introduccion-a-amazon-ec2", "11", "Introducción a Amazon EC2"),
    ]),
    ("02-modulo-linux", "Linux", [
        ("01-lab-225-227-linea-de-comandos", "225 / 227", "Línea de comandos"),
        ("02-lab-229-usuarios-y-grupos", "229", "Usuarios y grupos"),
        ("03-lab-231-edicion-de-archivos", "231", "Edición de archivos"),
        ("04-lab-233-trabajo-con-el-sistema-de-archivos", "233", "Trabajo con el sistema de archivos"),
        ("05-lab-235-trabajo-con-archivos", "235", "Trabajo con archivos"),
        ("06-lab-237-administracion-de-permisos-de-archivos", "237", "Administración de los permisos de archivos"),
        ("07-lab-247-trabajo-con-comandos", "247", "Trabajo con comandos"),
        ("08-lab-239-procesos-administrativos", "239", "Procesos administrativos"),
        ("09-lab-241-servicios-administrativos", "241", "Servicios administrativos"),
        ("10-lab-249-el-shell-bash", "249", "El shell Bash"),
        ("11-lab-251-scripts-del-shell", "251", "Scripts del shell"),
        ("12-lab-243-administracion-del-software", "243", "Administración del software"),
        ("13-lab-245-administracion-de-archivos-de-registro", "245", "Administración de archivos de registro"),
        ("14-lab-253-desafio-scripting-de-shell", "253", "Desafío: scripting de shell"),
    ]),
    ("03-modulo-redes", "Redes", [
        ("01-lab-261-direcciones-ip-publicas-y-privadas", "261", "Direcciones IP públicas y privadas"),
        ("02-lab-262-direcciones-estaticas-y-dinamicas", "262", "Direcciones estáticas y dinámicas"),
        ("03-lab-263-crear-subredes-en-una-vpc", "263", "Crear subredes en una VPC"),
        ("04-lab-264-recursos-de-red-para-una-vpc", "264", "Recursos de red para una VPC"),
        ("05-lab-266-solucion-de-problemas-de-una-red", "266", "Solución de problemas de una red"),
        ("06-lab-267-creacion-de-vpc-y-ec2", "267", "Creación de una VPC y una instancia EC2"),
    ]),
    ("04-modulo-seguridad", "Seguridad", [
        ("01-lab-276-endurecimiento-de-la-red", "276", "Endurecimiento de la red"),
        ("02-lab-277-endurecimiento-de-sistemas", "277", "Endurecimiento de sistemas"),
        ("03-lab-278-proteccion-de-datos-mediante-cifrado", "278", "Protección de datos mediante cifrado"),
        ("04-lab-279-iam", "279", "AWS Identity and Access Management (IAM)"),
        ("05-lab-280-firewall-contra-malware", "280", "Firewall contra malware"),
        ("06-lab-281-supervisar-una-instancia-ec2", "281", "Supervisar una instancia EC2"),
    ]),
    ("05-modulo-python", "Python", [
        ("01-laboratorios-python", "—", "Laboratorios de Python"),
    ]),
    ("06-modulo-bases-de-datos", "Bases de datos", [
        ("01-lab-268-operaciones-de-tablas", "268", "Operaciones de tablas de base de datos"),
        ("02-lab-269-insertar-actualizar-eliminar-datos", "269", "Insertar, actualizar y eliminar datos"),
        ("03-lab-270-seleccion-de-datos", "270", "Selección de datos"),
        ("04-lab-271-busqueda-condicional", "271", "Búsqueda condicional"),
        ("05-lab-272-funciones-sql", "272", "Trabajar con funciones"),
        ("06-lab-273-organizacion-de-datos", "273", "Organización de datos"),
        ("07-lab-160-crear-un-servidor-de-base-de-datos", "160", "Crear un servidor de base de datos (Amazon RDS)"),
        ("08-lab-274-amazon-aurora", "274", "Introducción a Amazon Aurora"),
        ("09-lab-275-amazon-dynamodb", "275", "Introducción a Amazon DynamoDB"),
        ("10-lab-162-desafio-servidor-rds", "162", "Desafío: crear un servidor de Amazon RDS"),
    ]),
    ("07-modulo-arquitectura-de-aws", "Arquitectura de AWS", [
        ("01-conceptos-de-arquitectura", "—", "AWS CAF, Well-Architected Framework y alta disponibilidad"),
    ]),
    ("08-modulo-operaciones-del-sistema", "Operaciones del sistema", [
        ("01-lab-168-instalar-y-configurar-aws-cli", "168", "Instalar y configurar AWS CLI"),
    ]),
    ("09-modulo-herramientas-de-automatizacion", "Herramientas de automatización", [
        ("01-lab-169-aws-systems-manager", "169", "Uso de AWS Systems Manager"),
    ]),
    ("10-modulo-servidores", "Servidores", [
        ("01-lab-170-sitio-web-estatico", "170", "Creación de un sitio web estático"),
        ("02-lab-171-creacion-de-instancias-ec2", "171", "Creación de instancias EC2"),
        ("03-lab-172-ejercicio-de-instancia-ec2", "172", "Ejercicio de instancia EC2"),
        ("04-lab-173-solucion-de-problemas-al-crear-instancias", "173", "Solución de problemas al crear una instancia"),
    ]),
    ("11-modulo-escalado-y-resolucion-de-nombres", "Escalado y resolución de nombres", [
        ("01-lab-174-escalado-y-balanceo-de-carga", "174", "Escalado y balanceo de carga de una arquitectura"),
        ("02-lab-175-escalado-automatico", "175", "Uso del escalado automático en AWS"),
        ("03-lab-176-route-53-enrutamiento-por-conmutacion-por-error", "176", "Amazon Route 53: enrutamiento por conmutación por error"),
    ]),
    ("12-modulo-serverless-y-contenedores", "Serverless y contenedores", [
        ("01-lab-178-trabajo-con-aws-lambda", "178", "Trabajo con AWS Lambda"),
        ("02-lab-177-desafio-aws-lambda", "177", "Desafío: ejercicio de AWS Lambda"),
    ]),
    ("13-modulo-servicios-de-bases-de-datos", "Servicios de bases de datos de AWS", [
        ("01-lab-179-migracion-a-amazon-rds", "179", "Migración a Amazon RDS"),
    ]),
    ("14-modulo-servicios-de-redes", "Servicios de redes", [
        ("01-lab-180-configuracion-de-amazon-vpc", "180", "Configuración de Amazon VPC"),
        ("02-lab-181-solucion-de-problemas-de-una-vpc", "181", "Solución de problemas de una VPC"),
    ]),
    ("15-modulo-almacenamiento-y-archivado", "Almacenamiento y archivado", [
        ("01-lab-182-trabajo-con-amazon-ebs", "182", "Trabajo con Amazon EBS"),
        ("02-lab-183-administracion-del-almacenamiento", "183", "Administración del almacenamiento"),
        ("03-lab-184-desafio-amazon-s3", "184", "Desafío: ejercicio sobre Amazon S3"),
        ("04-lab-185-trabajo-con-amazon-s3", "185", "Trabajo con Amazon S3"),
    ]),
    ("16-modulo-monitoreo-y-seguridad", "Monitoreo y seguridad", [
        ("01-lab-186-monitoreo-de-aplicaciones-e-infraestructura", "186", "Monitoreo de aplicaciones e infraestructura"),
        ("02-lab-187-trabajo-con-aws-cloudtrail", "187", "Trabajo con AWS CloudTrail"),
    ]),
    ("17-modulo-administracion-del-consumo-de-recursos", "Administración del consumo de recursos", [
        ("01-lab-188-administracion-de-recursos-con-etiquetas", "188", "Administración de recursos mediante etiquetado"),
        ("02-lab-189-optimizar-la-utilizacion", "189", "Optimizar la utilización"),
    ]),
    ("18-modulo-implementacion-automatica-y-repetible", "Implementación automática y repetible", [
        ("01-lab-190-automatizacion-con-cloudformation", "190", "Automatización de implementaciones con AWS CloudFormation"),
        ("02-lab-191-solucion-de-problemas-en-cloudformation", "191", "Resolución de problemas en implementaciones de CloudFormation"),
        ("03-lab-192-desafio-cloudformation", "192", "Desafío: AWS CloudFormation"),
    ]),
]


def generar():
    total = hechos = 0
    bloques = []
    for mod_dir, mod_titulo, labs in CATALOGO:
        num_mod = mod_dir[:2]
        filas = []
        for lab_dir, num, titulo in labs:
            total += 1
            ruta = f"{mod_dir}/{lab_dir}"
            if (RAIZ / ruta / "README.md").exists():
                hechos += 1
                filas.append(f"| {num} | [{titulo}]({ruta}/) | ✅ |")
            else:
                filas.append(f"| {num} | {titulo} | ⏳ |")
        bloques.append(f"### {num_mod} · {mod_titulo}\n\n| Lab | Tema | Estado |\n|---|---|:---:|\n" + "\n".join(filas))
    progreso = f"**Progreso:** {hechos} de {total} laboratorios documentados (✅ documentado · ⏳ pendiente)"
    return progreso + "\n\n" + "\n\n".join(bloques)


def main():
    readme = RAIZ / "README.md"
    texto = readme.read_text(encoding="utf-8")
    if INICIO not in texto or FIN not in texto:
        raise SystemExit(f"No encontré los marcadores {INICIO} y {FIN} en README.md")
    antes, resto = texto.split(INICIO, 1)
    _, despues = resto.split(FIN, 1)
    readme.write_text(f"{antes}{INICIO}\n{generar()}\n{FIN}{despues}", encoding="utf-8")
    print("Índice actualizado.")


if __name__ == "__main__":
    main()
