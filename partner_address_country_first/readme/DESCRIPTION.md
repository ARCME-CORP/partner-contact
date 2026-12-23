Reorders the address fields on partner forms so users select Country first,
followed by State/Province, City, and ZIP:

- `country_id`
- `state_id`
- `city_id` (when `base_address_extended` is installed)
- `city`
- `zip`

Because it overrides `_view_get_address`, the order applies consistently
across the main partner form, inner contact (`child_ids`) forms, the address
form, and any custom `address_view_id`, regardless of the company country's
`address_format`.
