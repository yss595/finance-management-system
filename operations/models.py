from django.db import models
from django.core.exceptions import ValidationError
from datetime import date


class FinancialOperation(models.Model):
    OPERATION_TYPES = [
        ('income', '收入'),
        ('expense', '支出'),
    ]

    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Amount")
    description = models.CharField(max_length=255, verbose_name="description")
    operation_type = models.CharField(max_length=10, choices=OPERATION_TYPES, verbose_name="operation_type")
    category = models.CharField(max_length=100, verbose_name="category")
    operation_date = models.DateField(default=date.today, verbose_name="operation_date")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="created_at")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="updated_at")

    def clean(self):
        """数据验证"""
        if self.operation_date > date.today():
            raise ValidationError({'operation_date': 'The operation date cannot be in the future'})
        if self.amount <= 0:
            raise ValidationError({'amount': 'Amount must be positive'})

    def save(self, *args, **kwargs):
        self.full_clean()  # 调用验证
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_operation_type_display()}: {self.amount} - {self.description}"

    class Meta:
        verbose_name = "财务操作"
        verbose_name_plural = "财务操作"
        ordering = ['-operation_date', '-created_at']