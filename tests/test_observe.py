import unittest

from observe import observe


def example(log_fields):
    return f"""def open_return(request, *, write_log, contact_customer):
    write_log({log_fields})
    contact_customer(email=request.email)
"""


class Observations(unittest.TestCase):
    def test_order_and_case_are_distinct_fields(self):
        rows = observe(example("order_id=request.order_id, case_id=request.case_id"))
        self.assertEqual([r["data"] for r in rows], ["Orders.ID", "Returns.CaseID", "Customer.Email"])
        self.assertEqual(rows[0]["recipient"], "Support logs / EU")
        self.assertEqual(rows[2]["recipient"], "Returns CRM")

    def test_source_field_and_line_even_when_the_key_is_renamed(self):
        rows = observe(example("order_id=request.order_id,\n              debug_value=request.email"))
        self.assertEqual(rows[1]["data"], "Customer.Email")
        self.assertEqual(rows[1]["evidence"], ["returns.py:3"])
        self.assertEqual(rows[1]["recipient"], "Support logs / EU")

    def test_reject_unmodeled_expressions(self):
        for fields in ("", "**request", "request.order_id", "a=request.unknown", "a=str(request.email)"):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                observe(example(fields))

    def test_no_unrecognized_send_or_missing_sink(self):
        source = example("order_id=request.order_id")
        for variant in (source.replace("write_log(", "send_analytics("), source.split("    contact_customer(")[0]):
            with self.assertRaises(ValueError):
                observe(variant)
