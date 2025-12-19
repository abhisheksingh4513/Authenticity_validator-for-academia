export interface Certificate {
  id: string;
  organization_id?: string | null;
  uploader_user_id?: string | null;
  s3_key?: string | null;
  file_hash: string;
  ocr_text?: string | null;
  metadata?: Record<string, any> | null;
  status: string;
  blockchain_tx?: string | null;
  created_at: string;
  updated_at: string;
  presigned_url?: string | null;
}
