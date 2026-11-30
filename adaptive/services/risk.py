"""At-risk prediction.

Uses scikit-learn MLPClassifier / LogisticRegression when available and
falls back to a transparent logistic formula in pure Python otherwise.
Features: average score, mastery mean, completion rate, attempt count,
recent trend. The fallback keeps the platform working without sklearn.
"""
import math
def _sigmoid(x): return 1.0/(1.0+math.exp(-x))
def logistic_risk(features):
    avg=features.get("avg_score",0.5); mastery=features.get("mean_mastery",0.5)
    completion=features.get("completion_rate",0.5); trend=features.get("recent_trend",0.0)
    # Negative weights for positive signals, positive intercept for baseline risk.
    z=1.4 -2.2*avg -1.8*mastery -1.2*completion -1.0*trend
    return round(_sigmoid(z),4)
def extract_features(student):
    from adaptive.models import TopicMastery
    from courses.models import Enrollment
    from quizzes.models import Attempt
    attempts=list(Attempt.objects.filter(student=student,score_percent__isnull=False).order_by("submitted_at"))
    scores=[a.score_percent/100.0 for a in attempts]
    avg=sum(scores)/len(scores) if scores else 0.0
    masteries=list(TopicMastery.objects.filter(student=student).values_list("mastery",flat=True))
    mean_mastery=sum(masteries)/len(masteries) if masteries else 0.0
    enrollments=Enrollment.objects.filter(student=student)
    rates=[e.progress_percent()/100.0 for e in enrollments]
    completion=sum(rates)/len(rates) if rates else 0.0
    trend=0.0
    if len(scores)>=2:
        trend=(scores[-1]-scores[0])
    return {"avg_score":round(avg,4),"mean_mastery":round(mean_mastery,4),"completion_rate":round(completion,4),"recent_trend":round(trend,4),"attempt_count":len(scores)}
def predict_risk(student):
    features=extract_features(student)
    risk=None; method="logistic-fallback"
    try:
        import numpy as np
        from sklearn.neural_network import MLPClassifier
        # Train a compact model on synthetic labelled patterns each call;
        # deterministic seed keeps behaviour stable in tests and demos.
        X=[]; y=[]
        for avg in (0.2,0.4,0.6,0.8,0.95):
            for mastery in (0.2,0.5,0.8):
                for completion in (0.1,0.5,0.9):
                    label=1 if (avg<0.55 or mastery<0.4 or completion<0.3) else 0
                    X.append([avg,mastery,completion,0.0]); y.append(label)
        model=MLPClassifier(hidden_layer_sizes=(12,),max_iter=400,random_state=42)
        model.fit(X,y)
        vec=np.array([[features["avg_score"],features["mean_mastery"],features["completion_rate"],features["recent_trend"]]])
        if hasattr(model,"predict_proba"):
            risk=float(model.predict_proba(vec)[0][list(model.classes_).index(1)]) if 1 in list(model.classes_) else float(1-model.predict_proba(vec)[0][0])
            method="mlpclassifier"
    except Exception:
        risk=None
    if risk is None:
        risk=logistic_risk(features)
    is_at=risk>=0.55
    reasons=[]
    if features["avg_score"]<0.55: reasons.append("average quiz score below 55 percent")
    if features["mean_mastery"]<0.4: reasons.append("topic mastery below 0.40")
    if features["completion_rate"]<0.3: reasons.append("course completion below 30 percent")
    if not reasons and is_at: reasons.append("combined performance signals indicate risk")
    if not is_at: reasons.append("performance signals within expected range")
    return {"risk_score":round(float(risk),4),"is_at_risk":bool(is_at),"reason":"; ".join(reasons),"features":features,"method":method}
def assess_and_save(student):
    from adaptive.models import RiskAssessment
    result=predict_risk(student)
    return RiskAssessment.objects.create(student=student,risk_score=result["risk_score"],is_at_risk=result["is_at_risk"],reason=result["reason"])
