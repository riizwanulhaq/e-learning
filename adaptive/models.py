from django.conf import settings
from django.db import models
class TopicMastery(models.Model):
    student=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="masteries")
    topic=models.CharField(max_length=120,db_index=True)
    mastery=models.FloatField(default=0.0)
    attempts=models.PositiveIntegerField(default=0)
    last_score=models.FloatField(default=0.0)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta: unique_together=[("student","topic")]
    def __str__(self): return f"{self.student} {self.topic} {self.mastery:.2f}"
    @property
    def level_label(self):
        if self.mastery>=0.85: return "advanced"
        if self.mastery>=0.6: return "proficient"
        if self.mastery>=0.35: return "developing"
        return "beginning"
class RiskAssessment(models.Model):
    student=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="risk_assessments")
    risk_score=models.FloatField(default=0.0)
    is_at_risk=models.BooleanField(default=False)
    reason=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=["-created_at"]
