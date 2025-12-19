Param(
  [string]$FilePath = "samples/sample.png"
)

$metadata = '{"organization_id":null,"uploader_user_id":null}'

curl.exe -X POST "http://localhost:8000/api/v1/certificates/upload" `
  -H "Content-Type: multipart/form-data" `
  -F "file=@$FilePath" `
  -F "metadata=$metadata"
