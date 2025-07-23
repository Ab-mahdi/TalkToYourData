output "lambda_function_name" {
  value = aws_lambda_function.thumbnail_lambda.function_name
}

output "lambda_function_arn" {
  value = aws_lambda_function.thumbnail_lambda.arn
}

output "s3_bucket_notification_id" {
  value = aws_s3_bucket_notification.photo_upload.id
} 