provider "aws" {
  region = "eu-central-1"
}

resource "aws_db_instance" "portfolio_db" {
  identifier        = "portfolio-db"
  engine            = "postgres"
  engine_version    = "16"
  instance_class    = "db.t3.micro"
  allocated_storage = 20

  db_name  = "portfoliodb"
  username = "adminuser"
  password = var.db_password

  skip_final_snapshot = true
  publicly_accessible = true

  tags = {
    Name = "portfolio-db"
  }
}