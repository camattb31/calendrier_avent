BEGIN TRANSACTION READ ONLY;
-- Lecture seule. Aucun appel de fonction métier, aucune écriture.
WITH expected(signature) AS (VALUES
 ('public.advent_me()'),
 ('public.advent_calendar()'),
 ('public.advent_play(integer,text,text)'),
 ('public.advent_gift(integer)'),
 ('public.advent_admin(text,integer,jsonb)'),
 ('public.advent_admin_word(integer,text)'),
 ('public.advent_progress_get(integer)'),
 ('public.advent_progress_save(integer,jsonb,bigint)'),
 ('public.advent_shared_get(integer)'),
 ('public.advent_shared_save(integer,jsonb,bigint)'),
 ('public.advent_pastry(text)'),
 ('public.advent_memories(text,integer[])'),
 ('public.advent_oracle(text,jsonb)'),
 ('public.advent_capsule(text,text)')
), resolved AS (SELECT signature,to_regprocedure(signature) AS oid FROM expected)
SELECT r.signature, CASE WHEN p.oid IS NULL THEN 'ABSENTE / signature différente'
 WHEN NOT has_function_privilege('authenticated',p.oid,'EXECUTE') THEN 'EXECUTE authenticated absent'
 WHEN has_function_privilege('anon',p.oid,'EXECUTE') THEN 'ATTENTION : accessible anon'
 ELSE 'Présente, droits attendus' END AS diagnostic,
 pg_get_function_arguments(p.oid) AS arguments
FROM resolved r LEFT JOIN pg_proc p ON p.oid=r.oid ORDER BY r.signature;

-- Dépendances et tables privées : ne liste aucune donnée personnelle.
WITH expected(name) AS (VALUES ('advent_private.word_bank'),('advent_private.profiles'),('advent_private.calendar_days'),('advent_private.day_progress'),('advent_private.wordle_attempts'),('advent_private.module_progress'),('advent_private.shared_activities'),('advent_private.pastry_draws'),('advent_private.memory_rankings'),('advent_private.oracle_predictions'),('advent_private.oracle_results'),('advent_private.capsule_letters'),('public.advent_puzzle_saves'))
SELECT e.name,c.oid IS NOT NULL AS presente,c.relrowsecurity AS rls,
 CASE WHEN c.oid IS NOT NULL THEN has_table_privilege('anon',c.oid,'SELECT') END AS lecture_anon
FROM expected e LEFT JOIN pg_class c ON c.oid=to_regclass(e.name) ORDER BY e.name;

SELECT to_regprocedure('advent_private.require_gift_access(integer)') IS NOT NULL AS controle_cadeau,
 to_regprocedure('advent_private.can_access_gift(integer)') IS NOT NULL AS autorisation_cadeau;

SELECT b.id,b.public,count(o.id) AS fichiers FROM storage.buckets b LEFT JOIN storage.objects o ON o.bucket_id=b.id WHERE b.id='advent-media' GROUP BY b.id,b.public;

-- Vérifier les droits directs et les politiques; aucun contenu personnel.
SELECT n.nspname AS schema_name, c.relname AS table_name, c.relrowsecurity AS rls,
 has_table_privilege('authenticated',c.oid,'SELECT') AS auth_select,
 has_table_privilege('authenticated',c.oid,'INSERT') AS auth_insert,
 has_table_privilege('authenticated',c.oid,'UPDATE') AS auth_update,
 has_table_privilege('authenticated',c.oid,'DELETE') AS auth_delete
FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
WHERE c.relkind IN ('r','p') AND (n.nspname='advent_private' OR (n.nspname='public' AND c.relname='advent_puzzle_saves'))
ORDER BY 1,2;

SELECT schemaname,tablename,policyname,roles,cmd,qual,with_check
FROM pg_policies WHERE schemaname='advent_private' OR (schemaname='public' AND tablename='advent_puzzle_saves')
 OR (schemaname='storage' AND tablename='objects' AND policyname LIKE 'advent_media_%')
ORDER BY 1,2,3;

SELECT role,count(*) AS nombre FROM advent_private.profiles GROUP BY role ORDER BY role;
ROLLBACK;
