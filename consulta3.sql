# +++ SIRVE NO BORRAR +++
#
# Genera una base consolidada de exámenes registrados
# durante la gestión 2026.
#
# Integra datos del paciente, examen, tipo de examen,
# formularios asociados y tipo de formulario.
#
# Incluye el contenido completo del campo DATA
# de los formularios para análisis posterior
# y extracción de variables.

SELECT 
    pa.id_paciente,
    pa.nro_historia_clinica,
    pa.ci_pasaporte,
    pa.nombre,
    pa.ap_paterno,
    pa.ap_materno,
    pa.sexo,
    pa.fecha_nacimiento,
    pa.id_geografia AS id_geografia_paciente,
    pa.extranjero,

    ex.id_examen,
    ex.id_paciente AS id_paciente_examen,
    ex.id_tipo_examen,
    te.nombre AS nombre_tipo_examen,
    ex.created_at AS fecha_registro_examen,
    ex.deleted_at AS fecha_eliminacion_examen,

    fo.id_formulario,
    fo.id_examen AS id_examen_formulario,
    fo.codigo_tipo_formulario,
    tf.nombre AS nombre_tipo_formulario,
    tf.orden_despliegue,
    fo.informacion_adicional,
    fo.titulo,
    fo.`data`,
    fo.created_at AS fecha_registro_formulario,
    fo.deleted_at AS fecha_eliminacion_formulario

FROM paciente pa
LEFT JOIN examen ex 
    ON ex.id_paciente = pa.id_paciente
LEFT JOIN tipo_examen te 
    ON te.id_tipo_examen = ex.id_tipo_examen
LEFT JOIN formulario fo 
    ON fo.id_examen = ex.id_examen
LEFT JOIN tipo_formulario tf 
    ON tf.codigo_tipo_formulario = fo.codigo_tipo_formulario

WHERE ex.created_at >= '2023-01-01'
AND ex.created_at < '2024-01-01'
ORDER BY pa.id_paciente, ex.id_examen, fo.id_formulario;
















#sirve no borrar, INCLUYE INFORMACION LABORAL COMO EMPRESA Y OCUPACION
# Genera una base consolidada de exámenes 2026,
# integrando datos del paciente, examen,
# formularios, tipo de examen, última
# información laboral y empresa, incluyendo
# el contenido completo del campo DATA para
# análisis posterior.
/*
SELECT 
    pa.id_paciente,
    pa.nro_historia_clinica,
    pa.ci_pasaporte,
    pa.nombre,
    pa.ap_paterno,
    pa.ap_materno,
    pa.sexo,
    pa.fecha_nacimiento,
    pa.id_geografia AS id_geografia_paciente,
    pa.extranjero,

    ex.id_examen,
    ex.id_paciente AS id_paciente_examen,
    ex.id_tipo_examen,
    te.nombre AS nombre_tipo_examen,
    ex.created_at AS fecha_registro_examen,
    ex.deleted_at AS fecha_eliminacion_examen,

    fo.id_formulario,
    fo.id_examen AS id_examen_formulario,
    fo.codigo_tipo_formulario,
    tf.nombre AS nombre_tipo_formulario,
    tf.orden_despliegue,
    fo.informacion_adicional,
    fo.titulo,
    fo.`data`,
    fo.created_at AS fecha_registro_formulario,
    fo.deleted_at AS fecha_eliminacion_formulario,

    il.id AS id_informacion_laboral,
    il.ocupacion AS ocupacion_laboral,
    em.id_empresa,
    em.nombre AS nombre_empresa

FROM paciente pa
LEFT JOIN examen ex 
    ON ex.id_paciente = pa.id_paciente
LEFT JOIN tipo_examen te 
    ON te.id_tipo_examen = ex.id_tipo_examen
LEFT JOIN formulario fo 
    ON fo.id_examen = ex.id_examen
LEFT JOIN tipo_formulario tf 
    ON tf.codigo_tipo_formulario = fo.codigo_tipo_formulario

LEFT JOIN informacion_laborals il 
    ON il.id = (
        SELECT il2.id
        FROM informacion_laborals il2
        WHERE il2.id_paciente = pa.id_paciente
        ORDER BY il2.id DESC
        LIMIT 1
    )

LEFT JOIN empresa em 
    ON em.id_empresa = il.id_empresa

WHERE ex.created_at >= '2026-01-01'
AND ex.created_at < '2027-01-01'
ORDER BY pa.id_paciente, ex.id_examen, fo.id_formulario;
*/