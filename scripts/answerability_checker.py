class AnswerabilityChecker:
    def __init__(
        self,
        query_parser,
        schema_validator
    ):
        self.parser = query_parser
        self.validator = schema_validator

        self.real_estate_keywords = [
            "house",
            "home",
            "homes",
            "bed",
            "bedroom",
            "bath",
            "bathroom",
            "property",
            "properties",
            "listing",
            "listings",
            "price",
            "sqft",
            "pool",
            "garage",
            "condo",
            "townhome"
        ]

    def check_pre_query(self, query):
        query_lower = query.lower()

        has_real_estate_terms = any(
            keyword in query_lower
            for keyword in self.real_estate_keywords
        )

        if not has_real_estate_terms:
            return (
                False,
                "This doesn't appear to be a real estate question"
            )

        filters = self.parser.parse(query)

        valid, errors = self.validator.validate_query(filters)

        if not valid:
            return (
                False,
                "Query references invalid data: "
                + "; ".join(errors)
            )

        return True, "Query is answerable"

    def check_post_query(
        self,
        query,
        results_df
    ):
        if len(results_df) == 0:
            return (
                False,
                "No listings match your criteria"
            )

        if results_df.isnull().all().all():
            return (
                False,
                "Query returned no meaningful data"
            )

        return True, "Results found"