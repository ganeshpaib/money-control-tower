import 'package:money_control_tower/core/network/api_client.dart';

class TransactionsRepository {
  Future<Map<String, dynamic>> getTransactions({
    String? month,
    String? categoryId,
    String? type,
    String? search,
    int page = 1,
    int perPage = 50,
  }) async {
    final params = <String, dynamic>{
      'page': page,
      'per_page': perPage,
      if (month != null) 'month': month,
      if (categoryId != null) 'category_id': categoryId,
      if (type != null) 'type': type,
      if (search != null && search.isNotEmpty) 'search': search,
    };
    final response = await apiClient.get('/transactions', params: params);
    return response.data as Map<String, dynamic>;
  }

  Future<void> updateCategory(
    String txnId,
    String categoryId, {
    bool createRule = false,
    bool applyToExisting = false,
  }) async {
    await apiClient.patch('/transactions/$txnId/category', data: {
      'category_id': categoryId,
      'create_rule': createRule,
      'apply_to_existing': applyToExisting,
    });
  }

  Future<List<Map<String, dynamic>>> getCategories() async {
    final response = await apiClient.get('/categories');
    return (response.data as List).cast<Map<String, dynamic>>();
  }
}
