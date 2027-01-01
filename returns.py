"""A fictional store sends a debug event and queues a customer follow-up."""
from dataclasses import dataclass


@dataclass(frozen=True)
class ReturnRequest:
    order_id: str
    case_id: str
    email: str


def open_return(request: ReturnRequest, *, write_log, contact_customer) -> None:
    write_log(order_id=request.order_id, case_id=request.case_id)
    contact_customer(email=request.email)
