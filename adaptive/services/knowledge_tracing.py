"""Bayesian Knowledge Tracing (BKT) implementation in pure Python.

BKT tracks the probability a learner has mastered a skill using four
parameters: prior knowledge, learning rate, guess rate and slip rate.
Each observation (correct / incorrect) updates the posterior.
"""
import math
class KnowledgeTracer:
    def __init__(self, p_know=0.25, p_learn=0.18, p_guess=0.20, p_slip=0.10):
        self.p_know=p_know; self.p_learn=p_learn; self.p_guess=p_guess; self.p_slip=p_slip
    def _posterior(self, correct):
        p=self.p_know
        if correct:
            numerator=p*(1-self.p_slip)
            denominator=numerator + (1-p)*self.p_guess
        else:
            numerator=p*self.p_slip
            denominator=numerator + (1-p)*(1-self.p_guess)
        return numerator/denominator if denominator else p
    def update(self, correct):
        posterior=self._posterior(bool(correct))
        self.p_know=posterior + (1-posterior)*self.p_learn
        return round(self.p_know,4)
    def trace(self, observations):
        history=[]
        for obs in observations:
            history.append(self.update(obs))
        return history
    def predict_correct(self):
        return round(self.p_know*(1-self.p_slip)+(1-self.p_know)*self.p_guess,4)

def trace_from_scores(scores, threshold=0.6):
    tracer=KnowledgeTracer()
    return tracer.trace([s>=threshold for s in scores])

def mastery_probability(scores):
    tracer=KnowledgeTracer()
    tracer.trace([s>=0.6 for s in scores])
    return tracer.p_know
