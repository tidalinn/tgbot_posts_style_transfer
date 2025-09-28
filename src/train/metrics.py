import numpy as np
import torch
from transformers import EvalPrediction


def compute_metrics(eval_pred: EvalPrediction):
    preds = eval_pred.predictions
    labels = eval_pred.label_ids

    if isinstance(preds, np.ndarray):
        preds = torch.from_numpy(preds)

    if isinstance(labels, np.ndarray):
        labels = torch.from_numpy(labels)

    labels = labels[..., 1:].contiguous()
    preds = preds[..., :-1, :]

    loss_fct = torch.nn.CrossEntropyLoss(ignore_index=-100)
    loss = loss_fct(
        preds.reshape(-1, preds.size(-1)),
        labels.reshape(-1)
    )

    perplexity = torch.exp(loss)
    return {'perplexity': perplexity.item()}
