# UC-004: Set up a family with attributes and groups

Requested by: Marcos · Approved by: Marcos, 2026-12-15 · Guide target: new guide: product model setup

## Goal
Create an attribute, an attribute group and a product family, then connect them.

## Preconditions
None. The flow creates everything and deletes it. The account allows only 2 formula attributes, so the flow uses a text attribute.

## Steps
1. Create a text attribute (`POST /product-attribute-definitions`)
2. Create an attribute group (`POST /product-attribute-groups`)
3. Create a product family (`POST /product-families`)
4. Link the attribute to the group (`POST /product-attribute-groups/{product_attribute_group_id}/-/link/product-attribute-groupings/product_attribute_definition_id/{attribute_identifier}`)
5. Link the attribute to the family (`POST /product-families/{product_family_id}/-/link/product-family-attributes/product_attribute_definition_id/{attribute_identifier}`)
6. Read the group, the family and the attribute to confirm the links (`GET` on each)
7. Unlink both, then delete the family, the group and the attribute (`DELETE` on the link routes and on each resource)
8. Can an earlier test finding be repeated: families were read-only before December? (question: the December spec has `POST /product-families`; the flow finds out whether it works)

## Expected end state
The attribute shows in the group and in the family after linking, and in neither after unlinking; nothing is left behind.

## Variations worth checking
Duplicate names (the status for a duplicate differed between resources in earlier tests). A product created in the family.
