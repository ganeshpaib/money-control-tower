import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'categories_repository.dart';

final categoriesRepositoryProvider =
    Provider((_) => CategoriesRepository());

final categoriesProvider =
    FutureProvider<List<Map<String, dynamic>>>((ref) {
  return ref.read(categoriesRepositoryProvider).listCategories();
});
