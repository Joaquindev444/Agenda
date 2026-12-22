BEGIN;

CREATE TABLE public.clientes (
	id uuid NOT NULL DEFAULT gen_random_uuid(),
	user_id uuid NOT NULL REFERENCES auth.users (id) ON DELETE CASCADE,
	nombre text NOT NULL,
	numero text NOT NULL,
	created_at timestamptz NOT NULL DEFAULT now(),
	CONSTRAINT clientes_pkey PRIMARY KEY (id),
	CONSTRAINT clientes_user_id_id_key UNIQUE (user_id, id),
	CONSTRAINT clientes_user_nombre_numero_key
		UNIQUE (user_id, nombre, numero)
);

CREATE TABLE public.tipos_trenzas (
	id uuid NOT NULL DEFAULT gen_random_uuid(),
	user_id uuid NOT NULL REFERENCES auth.users (id) ON DELETE CASCADE,
	nombre text NOT NULL,
	created_at timestamptz NOT NULL DEFAULT now(),
	CONSTRAINT tipos_trenzas_pkey PRIMARY KEY (id),
	CONSTRAINT tipos_trenzas_user_id_id_key UNIQUE (user_id, id),
	CONSTRAINT tipos_trenzas_user_nombre_key UNIQUE (user_id, nombre)
);

ALTER TABLE public.turnos
	ADD COLUMN cliente_id uuid,
	ADD COLUMN tipo_trenzas_id uuid;

INSERT INTO public.clientes (user_id, nombre, numero)
SELECT DISTINCT user_id, nombre, numero
FROM public.turnos
ON CONFLICT (user_id, nombre, numero) DO NOTHING;

INSERT INTO public.tipos_trenzas (user_id, nombre)
SELECT DISTINCT user_id, tipo_trenzas
FROM public.turnos
ON CONFLICT (user_id, nombre) DO NOTHING;

UPDATE public.turnos AS turno
SET cliente_id = cliente.id
FROM public.clientes AS cliente
WHERE turno.cliente_id IS NULL
	AND cliente.user_id = turno.user_id
	AND cliente.nombre = turno.nombre
	AND cliente.numero = turno.numero;

UPDATE public.turnos AS turno
SET tipo_trenzas_id = tipo.id
FROM public.tipos_trenzas AS tipo
WHERE turno.tipo_trenzas_id IS NULL
	AND tipo.user_id = turno.user_id
	AND tipo.nombre = turno.tipo_trenzas;

DO $$
BEGIN
	IF EXISTS (
		SELECT 1
		FROM public.turnos
		WHERE cliente_id IS NULL OR tipo_trenzas_id IS NULL
	) THEN
		RAISE EXCEPTION
			'No se pudieron relacionar todos los turnos; no se aplicaron los cambios.';
	END IF;
END;
$$;

ALTER TABLE public.turnos
	ALTER COLUMN cliente_id SET NOT NULL,
	ALTER COLUMN tipo_trenzas_id SET NOT NULL,
	ADD CONSTRAINT turnos_user_cliente_fkey
		FOREIGN KEY (user_id, cliente_id)
		REFERENCES public.clientes (user_id, id),
	ADD CONSTRAINT turnos_user_tipo_fkey
		FOREIGN KEY (user_id, tipo_trenzas_id)
		REFERENCES public.tipos_trenzas (user_id, id);

ALTER TABLE public.turnos
	DROP COLUMN nombre,
	DROP COLUMN numero,
	DROP COLUMN tipo_trenzas;

ALTER TABLE public.clientes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.tipos_trenzas ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.turnos ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS clientes_owner_all ON public.clientes;
CREATE POLICY clientes_owner_all ON public.clientes
	FOR ALL TO authenticated
	USING (auth.uid() = user_id)
	WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS tipos_trenzas_owner_all ON public.tipos_trenzas;
CREATE POLICY tipos_trenzas_owner_all ON public.tipos_trenzas
	FOR ALL TO authenticated
	USING (auth.uid() = user_id)
	WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS turnos_owner_all ON public.turnos;
CREATE POLICY turnos_owner_all ON public.turnos
	FOR ALL TO authenticated
	USING (auth.uid() = user_id)
	WITH CHECK (auth.uid() = user_id);

GRANT SELECT, INSERT, UPDATE, DELETE
	ON public.clientes, public.tipos_trenzas, public.turnos
	TO authenticated;

COMMIT;
