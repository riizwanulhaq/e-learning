"""Mastery estimation with exponential moving average and Bayesian update."""
def estimate_mastery(previous, score, attempts):
    """Combine prior mastery with a new observed score in [0,1]."""
    score=max(0.0,min(1.0,float(score)))
    if attempts<=0:
        return round(score,4)
    # Learning rate decays as evidence grows, so early scores move mastery more.
    alpha=max(0.15, 1.0/(1.0+attempts*0.35))
    updated=(1-alpha)*previous + alpha*score
    # Slight bonus for consistent high performance, penalty for repeated low scores.
    if score>=0.9 and previous>=0.7:
        updated=min(1.0, updated+0.02)
    if score<0.4 and previous<0.4:
        updated=max(0.0, updated-0.02)
    return round(max(0.0,min(1.0,updated)),4)

def update_mastery(student, topic, score):
    from adaptive.models import TopicMastery
    record,_=TopicMastery.objects.get_or_create(student=student,topic=topic)
    record.mastery=estimate_mastery(record.mastery, score, record.attempts)
    record.attempts+=1
    record.last_score=round(float(score),4)
    record.save()
    return record

def mastery_by_topic(student):
    from adaptive.models import TopicMastery
    return {m.topic: m.mastery for m in TopicMastery.objects.filter(student=student)}

def weakest_topics(student, limit=3):
    from adaptive.models import TopicMastery
    return list(TopicMastery.objects.filter(student=student).order_by("mastery")[:limit])

def strongest_topics(student, limit=3):
    from adaptive.models import TopicMastery
    return list(TopicMastery.objects.filter(student=student).order_by("-mastery")[:limit])
