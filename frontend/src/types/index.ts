export interface User {
  id: string
  email: string
  full_name: string
  avatar_url: string | null
  is_verified: boolean
  created_at: string
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
  user: User
}

export interface Document {
  id: string
  user_id: string
  title: string
  original_filename: string
  thumbnail_url: string | null
  page_count: number
  file_size: number
  status: 'uploading' | 'processing' | 'ready' | 'error'
  document_type: string
  metadata: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface DocumentBlock {
  id: string
  document_id: string
  parent_id: string | null
  block_type: BlockType
  content: BlockContent
  style: BlockStyle
  position: BlockPosition
  reading_order: number
  confidence: number
  is_locked: boolean
  created_at: string
  updated_at: string
}

export type BlockType =
  | 'title' | 'subtitle' | 'heading' | 'paragraph' | 'text'
  | 'list_item' | 'bullet_list' | 'numbered_list' | 'table'
  | 'image' | 'header' | 'footer' | 'logo' | 'signature'
  | 'page_number' | 'qr_code' | 'stamp' | 'placeholder' | 'separator'

export interface BlockContent {
  text?: string
  html?: string
  spans?: Array<{
    text: string
    font: string
    size: number
    flags: number
    color: number
  }>
  items?: Array<{ text: string }>
  rows?: string[][]
  headers?: string[]
  image_path?: string
  image_ext?: string
  alt_text?: string
  ocr_text?: string
  width?: number
  height?: number
  label?: string
}

export interface OCRExtractResponse {
  block_id: string
  extracted_text: string
  has_table: boolean
  structured_data: Record<string, unknown> | null
  image_path: string
}

export interface BlockStyle {
  font_family?: string
  font_size?: number
  font_color?: string
  bold?: boolean
  italic?: boolean
  underline?: boolean
  alignment?: 'left' | 'center' | 'right' | 'justify'
  line_spacing?: number
  paragraph_spacing?: number
  indentation?: number
  background_color?: string
  border_color?: string
  border_width?: number
}

export interface BlockPosition {
  x: number
  y: number
  width: number
  height: number
  page_number: number
  rotation?: number
}

export interface Template {
  id: string
  name: string
  description: string | null
  category: string
  thumbnail_url: string | null
  page_count: number
  is_public: boolean
  usage_count: number
  metadata: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface Project {
  id: string
  user_id: string
  document_id: string
  title: string
  status: 'draft' | 'completed' | 'archived'
  content_snapshot: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface ExportRecord {
  id: string
  document_id: string
  export_format: string
  file_path: string
  file_size: number
  created_at: string
}

export interface AIActionResponse {
  block_id: string
  original_content: BlockContent
  modified_content: BlockContent
  action_type: string
  processing_time_ms: number
}

export interface DocumentVersion {
  id: string
  document_id: string
  version_number: number
  change_description: string | null
  created_at: string
}

export interface DashboardStats {
  total_documents: number
  ai_actions: number
  exports: number
  total_blocks: number
}

export interface AISuggestion {
  block_id: string
  suggestion_type: string
  message: string
  severity: 'low' | 'medium' | 'high'
  original: string | null
  suggestion: string | null
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}
