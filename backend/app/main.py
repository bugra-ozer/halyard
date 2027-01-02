from app.constant import constant as con
from app.core import logger
from app.api.flags_n_rules import router as flags_n_rules_router
from app.api.evaluate import router as evaluate_router
from app.api.auth import router as auth_router
from app.api.api_keys import router as api_key_router
from fastapi import FastAPI
import logging

app=FastAPI()
log_handler=logger.LogHandler()
logger=logging.getLogger(__name__)

@app.get(con.HEALTH_ROUTE)
def health():
    return {con.KEY_STATUS: con.KEY_OK}

app.include_router(flags_n_rules_router)
app.include_router(evaluate_router)
app.include_router(auth_router)
app.include_router(api_key_router)