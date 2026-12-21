-- Chat messages contain health information. They must never be readable with the
-- public (anon) key that ships in the frontend bundle.
DROP POLICY IF EXISTS "Anyone can view chat messages" ON public.chat_messages;
