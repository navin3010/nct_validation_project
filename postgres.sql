-- CREATE SEQUENCE

CREATE SEQUENCE IF NOT EXISTS public.nct_validation_master_id_seq
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 2147483647
    CACHE 1;

-- Table: public.nct_validation_master

-- DROP TABLE IF EXISTS public.nct_validation_master;

-- Table: public.nct_validation_master

-- DROP TABLE IF EXISTS public.nct_validation_master;

CREATE TABLE IF NOT EXISTS public.nct_validation_master
(
    id integer NOT NULL DEFAULT nextval('nct_validation_master_id_seq'::regclass),
    revision character varying COLLATE pg_catalog."default",
    station integer,
    image_accuracy integer,
    test_status character varying COLLATE pg_catalog."default",
    tested_on character varying COLLATE pg_catalog."default",
    tested_by integer,
    created_on timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    updated_on timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    isactive boolean DEFAULT true,
    image bytea,
    source_number character varying COLLATE pg_catalog."default",
    class_type character varying COLLATE pg_catalog."default",
    superconfig_anode_size character varying COLLATE pg_catalog."default",
    predicted_anode_size character varying COLLATE pg_catalog."default",
    superconfig_shield_opening character varying COLLATE pg_catalog."default",
    predicted_shield_opening character varying COLLATE pg_catalog."default",
    image_path character varying COLLATE pg_catalog."default",
    CONSTRAINT nct_validation_master_pkey PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.nct_validation_master
    OWNER to postgres;

REVOKE ALL ON TABLE public.nct_validation_master FROM smartsputter_pg;

GRANT ALL ON TABLE public.nct_validation_master TO postgres;

GRANT SELECT ON TABLE public.nct_validation_master TO smartsputter_pg;