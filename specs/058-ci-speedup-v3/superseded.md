- master_id: SG-HUNT-BUDGETS-008
  unit: 0
  text: The gate shall restore the ccache on a pull-request run and save it only on a push to master.
  reason: Pull-request runs may now save their own content-addressed ccache archive when the pull request head belongs to the repository, so an iterative pull request restores its own cache while default-branch caches remain readable by every pull request.
  ruling: The old push-only rule is superseded by SG-HUNT-BUDGETS-336, which allows push saves and guarded same-repository pull-request saves; case rdct_product_cases::product.ci.ccache decides it.
- master_id: SG-FND-PROSE-024
  unit: 0
  text: The gate shall reject a commit whose author or committer differs from the required identity.
  reason: GitHub rebase merge records the merging user as committer, so a merged master commit may carry the owner committer while the author remains OmO <omo@speedgun-ng.local>.
  ruling: The old rule is superseded by SG-FND-PROSE-026, which keeps the OmO author and committer requirement and allows the owner committer only on merged master commits; case rdct_migrated_cases::migrated.commit.identity decides it.
