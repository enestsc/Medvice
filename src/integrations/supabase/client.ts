import { createClient, type SupabaseClient } from '@supabase/supabase-js';
import type { Database } from './types';

// Supabase is optional. Chat messages are only stored when both values are set
// (see docs/KURULUM.md). Without them the app works and stores nothing.
const url = import.meta.env.VITE_SUPABASE_URL as string | undefined;
const anonKey = import.meta.env.VITE_SUPABASE_ANON_KEY as string | undefined;

export const supabase: SupabaseClient<Database> | null =
  url && anonKey
    ? createClient<Database>(url, anonKey, { auth: { persistSession: false } })
    : null;
