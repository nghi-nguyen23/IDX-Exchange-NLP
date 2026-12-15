import nltk
nltk.download("punkt")
nltk.download("punkt_tab")

class ListingSummarizer:
    def extractive_summary(
        self,
        remarks,
        entities,
        listing_record=None,
        num_sentences=2
    ):
        if not remarks:
            return ""

        sentences = nltk.sent_tokenize(remarks)

        scores = []

        feature_keywords = [
            "pool",
            "garage",
            "ocean view",
            "mountain view",
            "updated kitchen",
            "remodeled",
            "fireplace",
            "backyard",
            "balcony",
            "solar",
            "gated",
            "view",
            "patio"
        ]

        for i, sentence in enumerate(sentences):
            score = 0
            sentence_lower = sentence.lower()

            # First sentence bonus
            if i == 0:
                score += 2

            # Feature mentions
            for feature in feature_keywords:
                if feature in sentence_lower:
                    score += 1

            scores.append(
                (score, i, sentence)
            )

        # Select best sentences from original remarks
        top_sentences = sorted(
            scores,
            key=lambda x: x[0],
            reverse=True
        )[:num_sentences]

        top_sentences = sorted(
            top_sentences,
            key=lambda x: x[1]
        )

        selected_text = " ".join(
            sentence
            for _, _, sentence in top_sentences
        )

        top_features = self._extract_top_features(
            remarks,
            max_features=2
        )

        # Add required structured listing information
        if listing_record is not None:
            beds = listing_record.get("beds")
            baths = listing_record.get("baths")
            price = listing_record.get("price")
            city = listing_record.get("L_City")

            details = []

            if beds is not None:
                details.append(f"{beds:g}-bedroom")

            if baths is not None:
                details.append(f"{baths:g}-bath")

            property_details = ", ".join(details)

            if price is not None:
                price_text = f"${price:,.0f}"
            else:
                price_text = "price unavailable"

            intro = (
                f"This {property_details} property in {city} "
                f"is listed at {price_text}."
            )

            feature_text = ""
            if top_features:
                feature_text = (
                    " Key features include "
                    + " and ".join(top_features)
                    + "."
                )

        return intro + feature_text + " " + selected_text


    def _extract_top_features(self, remarks, max_features=2):
        feature_keywords = [
            "pool",
            "garage",
            "ocean view",
            "mountain view",
            "updated kitchen",
            "remodeled",
            "fireplace",
            "backyard",
            "balcony",
            "solar",
            "gated",
            "patio",
            "hardwood floors",
            "high ceilings",
            "walk-in closet"
        ]

        remarks_lower = remarks.lower()

        features = [
            feature
            for feature in feature_keywords
            if feature in remarks_lower
        ]

        return features[:max_features]